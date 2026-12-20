import json, uuid, asyncio
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from sqlalchemy.orm import Session
from app.config import settings
from app.db import Base, engine, get_db
from app.models import Project, VideoJob
from app.schemas import GenerateRequest, GenerateResponse
from app.services.pipeline import run_pipeline

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="0.1.0")

@app.get("/", response_class=HTMLResponse)
def home():
    return Path("app/static/index.html").read_text(encoding="utf-8")

@app.post("/api/generate", response_model=GenerateResponse)
async def generate(payload: GenerateRequest, db: Session = Depends(get_db)):
    if len(payload.prompt) > settings.max_prompt_chars:
        raise HTTPException(413, "Prompt is too long.")
    project = db.get(Project, payload.project_id) if payload.project_id else None
    if project is None:
        project = Project(id=str(uuid.uuid4()), name=payload.project_name)
        db.add(project); db.commit(); db.refresh(project)
    job = VideoJob(id=str(uuid.uuid4()), project_id=project.id, prompt=payload.prompt)
    db.add(job); db.commit(); db.refresh(job)
    # Background task keeps the request responsive. For production, use Celery/Dramatiq.
    asyncio.create_task(_run_job(job.id, payload.model_dump(), project.id))
    return GenerateResponse(job_id=job.id, project_id=project.id, status="queued",
                            message="Your single-prompt production job has been queued.")

async def _run_job(job_id: str, data: dict, project_id: str):
    from app.db import SessionLocal
    db = SessionLocal()
    try:
        job, project = db.get(VideoJob, job_id), db.get(Project, project_id)
        await run_pipeline(db, job, project, data)
    except Exception as exc:
        job = db.get(VideoJob, job_id)
        if job:
            job.status, job.error = "failed", str(exc)
            db.commit()
    finally:
        db.close()

@app.get("/api/jobs/{job_id}")
def job_status(job_id: str, db: Session = Depends(get_db)):
    job = db.get(VideoJob, job_id)
    if not job: raise HTTPException(404, "Job not found.")
    return {"job_id": job.id, "status": job.status, "progress": job.progress,
            "error": job.error, "result": json.loads(job.result_json or "{}")}

@app.get("/api/jobs/{job_id}/download/{ratio}")
def download(job_id: str, ratio: str, db: Session = Depends(get_db)):
    if ratio not in ("9x16", "16x9"): raise HTTPException(400, "Unsupported ratio.")
    path = Path(settings.output_dir) / job_id / f"final_{ratio}.mp4"
    if not path.exists(): raise HTTPException(404, "Video is not ready.")
    return FileResponse(path, media_type="video/mp4", filename=f"social-origins-{ratio}.mp4")

@app.get("/api/projects/{project_id}/memory")
def project_memory(project_id: str, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project: raise HTTPException(404, "Project not found.")
    return json.loads(project.memory_json or "{}")
