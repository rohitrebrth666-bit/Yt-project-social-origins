import json
from sqlalchemy.orm import Session
from app.models import Project

def load_memory(project: Project) -> dict:
    try:
        return json.loads(project.memory_json or "{}")
    except json.JSONDecodeError:
        return {}

def update_memory(db: Session, project: Project, prompt: str, plan: dict | None = None):
    memory = load_memory(project)
    memory.setdefault("brand_rules", {
        "visual_style": "premium cinematic stylized 3D",
        "formats": ["9:16", "16:9"],
        "language": "natural Indian Hindi in Devanagari",
    })
    memory.setdefault("prompt_history", [])
    memory["prompt_history"].append(prompt[:1500])
    memory["prompt_history"] = memory["prompt_history"][-30:]
    if plan:
        memory["latest_scene_plan"] = plan
        memory["characters"] = plan.get("characters", memory.get("characters", []))
        memory["locations"] = plan.get("locations", memory.get("locations", []))
    project.memory_json = json.dumps(memory, ensure_ascii=False)
    db.add(project)
    db.commit()
