import json
from pathlib import Path
from sqlalchemy.orm import Session
from app.config import settings
from app.models import VideoJob, Project
from app.providers.factory import get_planner, get_video_provider, get_tts_provider
from app.services.memory import load_memory, update_memory
from app.services.render import render_final

async def run_pipeline(db: Session, job: VideoJob, project: Project, request_data: dict):
    job.status, job.progress = "planning", 5
    db.commit()
    memory = load_memory(project)
    planner = get_planner()
    plan = await planner.create_scene_plan(job.prompt, memory, request_data["duration_seconds"])
    update_memory(db, project, job.prompt, plan)

    job.status, job.progress = "generating_video", 15
    db.commit()
    workdir = Path(settings.output_dir) / job.id
    workdir.mkdir(parents=True, exist_ok=True)
    video_provider, tts_provider = get_video_provider(), get_tts_provider()
    clips = []
    for index, scene in enumerate(plan["scenes"], start=1):
        clip_path = workdir / f"scene_{index:03}.mp4"
        clips.append(await video_provider.generate_clip(scene, clip_path))
        job.progress = 15 + int(55 * index / max(1, len(plan["scenes"])))
        db.commit()

    job.status, job.progress = "voiceover", 75
    db.commit()
    narration = plan.get("narration", "")
    audio_path = await tts_provider.synthesize(narration, workdir / "voiceover.wav", request_data["narrator_voice"])

    job.status, job.progress = "rendering", 85
    db.commit()
    results = {}
    for ratio in request_data["formats"]:
        out = workdir / ("final_9x16.mp4" if ratio == "9:16" else "final_16x9.mp4")
        render_final(clips, audio_path, out, ratio)
        results[ratio] = f"/api/jobs/{job.id}/download/{ratio.replace(':','x')}"
    job.result_json = json.dumps({"videos": results, "scene_count": len(clips)}, ensure_ascii=False)
    job.status, job.progress = "completed", 100
    db.commit()
