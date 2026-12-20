from app.providers.base import UnconfiguredPlanner, UnconfiguredVideo, UnconfiguredTTS
from app.config import settings

def get_planner():
    # Add an official LLM adapter here; do not scrape consumer app endpoints.
    return UnconfiguredPlanner()

def get_video_provider():
    # Add an official video API adapter here.
    return UnconfiguredVideo()

def get_tts_provider():
    # Add an official Hindi TTS adapter here.
    return UnconfiguredTTS()
