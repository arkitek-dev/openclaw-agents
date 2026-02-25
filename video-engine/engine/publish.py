"""Publish module — social media distribution (stubbed).

Clean interface for posting videos to YouTube, TikTok, and Instagram.
Each platform has its own publisher class implementing a common interface.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from rich.console import Console

from config import get_settings

console = Console()


@dataclass
class PublishResult:
    """Result of a publish attempt."""

    platform: str
    success: bool
    url: Optional[str] = None
    post_id: Optional[str] = None
    error: Optional[str] = None


@dataclass
class VideoMetadata:
    """Metadata for publishing a video."""

    title: str
    description: str
    tags: list[str]
    thumbnail_path: Optional[Path] = None
    category: str = "Entertainment"
    visibility: str = "public"  # public, private, unlisted


class Publisher(ABC):
    """Abstract publisher interface."""

    @abstractmethod
    async def publish(self, video_path: Path, metadata: VideoMetadata) -> PublishResult:
        """Publish a video to the platform."""
        ...

    @abstractmethod
    async def check_auth(self) -> bool:
        """Verify API credentials are valid."""
        ...


class YouTubePublisher(Publisher):
    """YouTube publisher stub.

    TODO: Implement using YouTube Data API v3.
    - OAuth2 flow for authentication
    - Resumable upload for large files
    - Set title, description, tags, thumbnail, category, privacy
    """

    def __init__(self, api_key: str = ""):
        self.api_key = api_key

    async def publish(self, video_path: Path, metadata: VideoMetadata) -> PublishResult:
        console.print(f"[yellow]⚠ YouTube publish not yet implemented[/yellow]")
        console.print(f"  Would upload: {video_path.name}")
        console.print(f"  Title: {metadata.title}")
        return PublishResult(platform="youtube", success=False, error="Not implemented")

    async def check_auth(self) -> bool:
        return bool(self.api_key)


class TikTokPublisher(Publisher):
    """TikTok publisher stub.

    TODO: Implement using TikTok Content Posting API.
    - OAuth2 flow
    - Video upload (chunked for large files)
    - Caption, hashtags, music
    """

    def __init__(self, api_key: str = ""):
        self.api_key = api_key

    async def publish(self, video_path: Path, metadata: VideoMetadata) -> PublishResult:
        console.print(f"[yellow]⚠ TikTok publish not yet implemented[/yellow]")
        return PublishResult(platform="tiktok", success=False, error="Not implemented")

    async def check_auth(self) -> bool:
        return bool(self.api_key)


class InstagramPublisher(Publisher):
    """Instagram Reels publisher stub.

    TODO: Implement using Instagram Graph API.
    - Container creation → publish flow
    - Caption, hashtags, location
    """

    def __init__(self, api_key: str = ""):
        self.api_key = api_key

    async def publish(self, video_path: Path, metadata: VideoMetadata) -> PublishResult:
        console.print(f"[yellow]⚠ Instagram publish not yet implemented[/yellow]")
        return PublishResult(platform="instagram", success=False, error="Not implemented")

    async def check_auth(self) -> bool:
        return bool(self.api_key)


class PublishManager:
    """Manages publishing to multiple platforms."""

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.publishers: dict[str, Publisher] = {
            "youtube": YouTubePublisher(self.settings.youtube_api_key),
            "tiktok": TikTokPublisher(self.settings.tiktok_api_key),
            "instagram": InstagramPublisher(self.settings.instagram_api_key),
        }

    async def publish(
        self,
        video_path: Path,
        metadata: VideoMetadata,
        platforms: list[str] | None = None,
    ) -> list[PublishResult]:
        """Publish video to specified platforms (or all configured ones).

        Args:
            video_path: Path to the final video.
            metadata: Video metadata for publishing.
            platforms: List of platform names. None = all with valid auth.

        Returns:
            List of PublishResult for each attempted platform.
        """
        targets = platforms or list(self.publishers.keys())
        results: list[PublishResult] = []

        for name in targets:
            publisher = self.publishers.get(name)
            if not publisher:
                results.append(PublishResult(platform=name, success=False, error="Unknown platform"))
                continue

            if not await publisher.check_auth():
                results.append(PublishResult(platform=name, success=False, error="Not authenticated"))
                continue

            result = await publisher.publish(video_path, metadata)
            results.append(result)

        return results
