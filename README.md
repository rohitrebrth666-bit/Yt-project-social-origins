# SOCIAL ORIGINS — One-Prompt AI Video Generator

A GitHub-ready Python/FastAPI starter for a one-prompt-to-final-video workflow.

**Locked defaults**
- Visual style: premium cinematic stylized 3D
- Output formats: both 9:16 and 16:9
- User workflow: submit one master prompt; the backend plans scenes, generates assets through configured providers, assembles videos, and returns downloadable MP4s.

## Important
This repository is an orchestration system, not a video-generation model. Real video generation requires a valid provider API and billing/quota, or self-hosted GPU inference. No fake provider is included. Without credentials, jobs stop with a clear `provider_not_configured` error instead of pretending a video was generated.

## Features
- FastAPI API and responsive single-page frontend
- One master prompt submission
- Scene-plan and persistent project/character memory
- Provider adapter interfaces for LLM, video, and Hindi TTS
- FFmpeg-based assembly for both aspect ratios
- Job state tracking and MP4 download endpoints
- SQLite by default; can be upgraded to PostgreSQL
- Environment-based secrets; no API keys in source code

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000

## Configure providers
Set credentials in `.env`:
- `LLM_PROVIDER` / `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL`
- `VIDEO_PROVIDER` / `VIDEO_API_KEY` / `VIDEO_BASE_URL`
- `TTS_PROVIDER` / `TTS_API_KEY` / `TTS_BASE_URL`

Provider APIs differ. Implement the relevant adapter in `app/providers/` using that provider's official API documentation. The included adapters deliberately fail clearly until configured and implemented.

## Production notes
- Run workers separately from the web server for production.
- Store generated media in object storage (S3-compatible) rather than the app filesystem.
- Use a task queue (Celery/Redis or Dramatiq) for long-running generation.
- Add authentication, rate limiting, moderation, billing, quotas, and per-user storage isolation before public launch.
- Never expose provider keys to the browser.
- Both formats are rendered from the same scene assets. This does not mean the provider generates two independent videos for free; provider usage/cost still applies.
