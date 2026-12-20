from pydantic import BaseModel, Field
from typing import Literal

class GenerateRequest(BaseModel):
    project_id: str | None = None
    project_name: str = "SOCIAL ORIGINS"
    prompt: str = Field(min_length=20, max_length=20000)
    formats: list[Literal["9:16", "16:9"]] = ["9:16", "16:9"]
    duration_seconds: int = Field(default=45, ge=10, le=300)
    language: str = "Hindi (India), Devanagari"
    visual_style: str = "premium cinematic stylized 3D"
    narrator_voice: str = "natural Indian Hindi narrator"
    include_captions: bool = True
    include_music: bool = True
    include_sfx: bool = True

class GenerateResponse(BaseModel):
    job_id: str
    project_id: str
    status: str
    message: str
