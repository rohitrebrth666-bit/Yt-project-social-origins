from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

class ProviderNotConfigured(RuntimeError):
    pass

class PlannerProvider(ABC):
    @abstractmethod
    async def create_scene_plan(self, prompt: str, memory: dict, duration_seconds: int) -> dict:
        raise NotImplementedError

class VideoProvider(ABC):
    @abstractmethod
    async def generate_clip(self, scene: dict, output_path: Path) -> Path:
        raise NotImplementedError

class TTSProvider(ABC):
    @abstractmethod
    async def synthesize(self, text: str, output_path: Path, voice: str) -> Path:
        raise NotImplementedError

class UnconfiguredPlanner(PlannerProvider):
    async def create_scene_plan(self, prompt: str, memory: dict, duration_seconds: int) -> dict:
        raise ProviderNotConfigured("LLM provider is not configured. Set LLM_PROVIDER and credentials.")

class UnconfiguredVideo(VideoProvider):
    async def generate_clip(self, scene: dict, output_path: Path) -> Path:
        raise ProviderNotConfigured("Video provider is not configured. Connect an official video-generation API.")

class UnconfiguredTTS(TTSProvider):
    async def synthesize(self, text: str, output_path: Path, voice: str) -> Path:
        raise ProviderNotConfigured("Hindi TTS provider is not configured. Connect an official TTS API.")
