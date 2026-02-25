"""Application settings loaded from environment variables / .env file.

Uses pydantic-settings for type-safe configuration with sensible defaults.
All API keys and tunables live here so modules never read env vars directly.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- API Keys ---
    anthropic_api_key: str = ""
    replicate_api_token: str = ""
    elevenlabs_api_key: str = ""
    openai_api_key: str = ""

    # Future platforms
    youtube_api_key: str = ""
    tiktok_api_key: str = ""
    instagram_api_key: str = ""

    # --- Engine tunables ---
    default_min_duration: int = Field(default=15, description="Min scene duration in seconds")
    default_max_duration: int = Field(default=30, description="Max scene duration in seconds")
    output_dir: Path = Field(default=Path("output"), description="Where final videos are saved")
    log_level: str = "INFO"

    # --- Model selection ---
    director_model: str = "claude-sonnet-4-20250514"
    tts_provider: str = Field(default="elevenlabs", description="elevenlabs or openai")
    tts_voice: str = Field(default="adam", description="Voice ID for TTS")

    # --- ComfyUI / Replicate ---
    replicate_model: str = "zsxkib/wan-i2v:5a90f714e4e1bf2d0c3c0d4a76ce2a03"
    video_width: int = 1280
    video_height: int = 720
    video_fps: int = 24


@lru_cache
def get_settings() -> Settings:
    """Cached singleton settings instance."""
    return Settings()
