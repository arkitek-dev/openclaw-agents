"""Audio module — handles TTS voiceover, music, and SFX.

Supports ElevenLabs and OpenAI as TTS providers (swappable via config).
Music and SFX are stubbed with clear interfaces for future implementation.
"""

import asyncio
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

import httpx
from rich.console import Console

from config import get_settings
from engine.screenplay import SceneSpec

console = Console()


# ── TTS Provider Interface ────────────────────────────────────────────────────


class TTSProvider(ABC):
    """Abstract TTS provider — swap implementations without changing pipeline code."""

    @abstractmethod
    async def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        """Convert text to speech and save to output_path."""
        ...


class ElevenLabsTTS(TTSProvider):
    """ElevenLabs TTS implementation."""

    API_URL = "https://api.elevenlabs.io/v1/text-to-speech"

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        """Generate speech via ElevenLabs API.

        Args:
            text: Text to speak.
            voice: Voice ID or name.
            output_path: Where to save the audio file.

        Returns:
            Path to the generated audio file.
        """
        url = f"{self.API_URL}/{voice}"
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.5,
                "use_speaker_boost": True,
            },
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            output_path.write_bytes(resp.content)

        console.print(f"[green]✓ TTS (ElevenLabs): {output_path.name}[/green]")
        return output_path


class OpenAITTS(TTSProvider):
    """OpenAI TTS implementation."""

    API_URL = "https://api.openai.com/v1/audio/speech"

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def synthesize(self, text: str, voice: str, output_path: Path) -> Path:
        """Generate speech via OpenAI TTS API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "tts-1-hd",
            "input": text,
            "voice": voice if voice in ("alloy", "echo", "fable", "onyx", "nova", "shimmer") else "onyx",
            "response_format": "mp3",
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(self.API_URL, json=payload, headers=headers)
            resp.raise_for_status()
            output_path.write_bytes(resp.content)

        console.print(f"[green]✓ TTS (OpenAI): {output_path.name}[/green]")
        return output_path


# ── Audio Engine ──────────────────────────────────────────────────────────────


class AudioEngine:
    """Manages all audio generation: voiceover, music, SFX."""

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.output_dir = self.settings.output_dir / "audio"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Select TTS provider
        if self.settings.tts_provider == "openai" and self.settings.openai_api_key:
            self.tts: TTSProvider = OpenAITTS(self.settings.openai_api_key)
        else:
            self.tts = ElevenLabsTTS(self.settings.elevenlabs_api_key)

    async def generate_voiceover(self, spec: SceneSpec, project_id: str = "default") -> Optional[Path]:
        """Generate voiceover audio for a scene.

        Returns None if the scene has no narration text.
        """
        if not spec.narration_text.strip():
            return None

        out_dir = self.output_dir / project_id
        out_dir.mkdir(parents=True, exist_ok=True)
        output_path = out_dir / f"voiceover_{spec.scene_number:03d}.mp3"

        return await self.tts.synthesize(
            text=spec.narration_text,
            voice=self.settings.tts_voice,
            output_path=output_path,
        )

    async def generate_all_voiceovers(
        self,
        specs: list[SceneSpec],
        project_id: str = "default",
    ) -> dict[int, Optional[Path]]:
        """Generate voiceovers for all scenes in parallel.

        Returns:
            Dict mapping scene_number → audio path (or None if no narration).
        """
        tasks = [self.generate_voiceover(spec, project_id) for spec in specs]
        results = await asyncio.gather(*tasks)
        return {spec.scene_number: path for spec, path in zip(specs, results)}

    async def generate_music(
        self,
        mood: str,
        duration_seconds: float,
        project_id: str = "default",
        scene_number: int = 0,
    ) -> Path:
        """Generate or select background music for a scene.

        TODO: Integrate with a music generation API (Suno, MusicGen, etc.)
              For now, returns a placeholder path.
        """
        out_dir = self.output_dir / project_id
        out_dir.mkdir(parents=True, exist_ok=True)
        output_path = out_dir / f"music_{scene_number:03d}.mp3"

        # TODO: Implement music generation API call
        # Options: Suno API, Meta MusicGen via Replicate, stock music library
        console.print(f"[yellow]⚠ Music generation not yet implemented (mood: {mood}, {duration_seconds}s)[/yellow]")
        console.print(f"[yellow]  Placeholder: {output_path}[/yellow]")

        # Create empty placeholder
        output_path.touch()
        return output_path

    async def generate_sfx(self, description: str, output_path: Path) -> Path:
        """Generate or select a sound effect.

        TODO: Integrate with SFX generation/library API.
        """
        console.print(f"[yellow]⚠ SFX generation not yet implemented: {description}[/yellow]")
        output_path.touch()
        return output_path
