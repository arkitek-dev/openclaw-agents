"""Video generation module — generates video clips per scene via Replicate API.

Each scene's ComfyUI prompt is sent to a Replicate-hosted model.
Supports parallel generation of multiple scenes via async.
"""

import asyncio
from pathlib import Path
from typing import Optional

import httpx
import replicate
from rich.console import Console

from config import get_settings
from engine.screenplay import SceneSpec

console = Console()


class VideoGenerator:
    """Generates video clips from SceneSpecs using Replicate's API."""

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.output_dir = self.settings.output_dir / "clips"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _build_replicate_input(self, spec: SceneSpec) -> dict:
        """Build the input dict for the Replicate model."""
        return {
            "prompt": spec.comfyui_prompt.positive,
            "negative_prompt": spec.comfyui_prompt.negative,
            "width": spec.comfyui_prompt.width,
            "height": spec.comfyui_prompt.height,
            "num_frames": int(spec.duration_seconds * self.settings.video_fps),
            "fps": self.settings.video_fps,
            "guidance_scale": spec.comfyui_prompt.cfg_scale,
            "num_inference_steps": spec.comfyui_prompt.steps,
        }

    def generate_scene(self, spec: SceneSpec, project_id: str = "default") -> Path:
        """Generate a single scene's video clip synchronously.

        Args:
            spec: The scene specification with ComfyUI prompt.
            project_id: Project identifier for organizing output files.

        Returns:
            Path to the generated video clip.
        """
        output_path = self.output_dir / project_id / f"scene_{spec.scene_number:03d}.mp4"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        console.print(f"[cyan]Generating scene {spec.scene_number}...[/cyan]")

        input_data = self._build_replicate_input(spec)

        # TODO: Test with actual Replicate API — model ID may need updating
        output = replicate.run(
            self.settings.replicate_model,
            input=input_data,
        )

        # Replicate returns a URL or file iterator — download the result
        self._download_output(output, output_path)

        console.print(f"[green]✓ Scene {spec.scene_number} saved to {output_path}[/green]")
        return output_path

    async def generate_scene_async(self, spec: SceneSpec, project_id: str = "default") -> Path:
        """Async version — runs Replicate prediction and downloads result."""
        output_path = self.output_dir / project_id / f"scene_{spec.scene_number:03d}.mp4"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        console.print(f"[cyan]Generating scene {spec.scene_number} (async)...[/cyan]")

        input_data = self._build_replicate_input(spec)

        # Use replicate's async support via asyncio.to_thread for sync client
        # TODO: Switch to native async replicate client when available
        output = await asyncio.to_thread(
            replicate.run,
            self.settings.replicate_model,
            input=input_data,
        )

        await self._download_output_async(output, output_path)

        console.print(f"[green]✓ Scene {spec.scene_number} saved to {output_path}[/green]")
        return output_path

    async def generate_all_scenes(
        self,
        specs: list[SceneSpec],
        project_id: str = "default",
        max_concurrent: int = 3,
    ) -> list[Path]:
        """Generate all scenes in parallel with concurrency limit.

        Args:
            specs: List of scene specifications.
            project_id: Project identifier.
            max_concurrent: Max concurrent Replicate jobs.

        Returns:
            List of paths to generated clips, ordered by scene number.
        """
        semaphore = asyncio.Semaphore(max_concurrent)

        async def _gen(spec: SceneSpec) -> tuple[int, Path]:
            async with semaphore:
                path = await self.generate_scene_async(spec, project_id)
                return spec.scene_number, path

        tasks = [_gen(spec) for spec in specs]
        results = await asyncio.gather(*tasks)

        # Sort by scene number
        results.sort(key=lambda x: x[0])
        return [path for _, path in results]

    def _download_output(self, output, dest: Path) -> None:
        """Download Replicate output to local file."""
        if isinstance(output, str):
            # URL — download it
            with httpx.Client(timeout=120) as client:
                resp = client.get(output)
                resp.raise_for_status()
                dest.write_bytes(resp.content)
        elif hasattr(output, "__iter__"):
            # Iterator of bytes/URLs
            with open(dest, "wb") as f:
                for chunk in output:
                    if isinstance(chunk, bytes):
                        f.write(chunk)
                    elif isinstance(chunk, str):
                        # It's a URL — download
                        with httpx.Client(timeout=120) as client:
                            resp = client.get(chunk)
                            resp.raise_for_status()
                            f.write(resp.content)
        else:
            console.print(f"[yellow]Warning: Unexpected output type {type(output)}, saving as-is[/yellow]")
            dest.write_text(str(output))

    async def _download_output_async(self, output, dest: Path) -> None:
        """Async download of Replicate output."""
        if isinstance(output, str):
            async with httpx.AsyncClient(timeout=120) as client:
                resp = await client.get(output)
                resp.raise_for_status()
                dest.write_bytes(resp.content)
        elif hasattr(output, "__iter__"):
            # Fall back to sync download in thread
            await asyncio.to_thread(self._download_output, output, dest)
        else:
            dest.write_text(str(output))
