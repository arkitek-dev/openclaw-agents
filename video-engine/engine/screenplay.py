"""Screenplay module — expands the Director's ProductionPlan into detailed scene specs.

Takes each scene from the production plan and enriches it with ComfyUI-ready
prompts, precise timing, transition parameters, and narration chunking.
"""

from dataclasses import dataclass
from typing import Optional

from pydantic import BaseModel, Field

from config import get_settings
from engine.director import ProductionPlan, Scene


class ComfyUIPrompt(BaseModel):
    """Structured prompt ready for ComfyUI workflow injection."""

    positive: str = Field(..., description="Positive prompt for generation")
    negative: str = Field(
        default="blurry, low quality, watermark, text, deformed, ugly, oversaturated",
        description="Negative prompt",
    )
    style_preset: str = Field(default="cinematic", description="Style preset tag")
    width: int = 1280
    height: int = 720
    steps: int = 30
    cfg_scale: float = 7.5
    seed: int = -1  # -1 = random


class SceneSpec(BaseModel):
    """Fully specified scene ready for the generation pipeline."""

    scene_number: int
    description: str
    comfyui_prompt: ComfyUIPrompt
    duration_seconds: float
    transition_type: str
    transition_duration: float = Field(default=0.5, description="Transition duration in seconds")
    narration_text: str
    narration_start_offset: float = Field(default=0.0, description="When narration starts relative to scene start")
    music_mood: str
    camera_direction: str
    camera_params: dict = Field(default_factory=dict, description="Extra camera movement params for post-processing")


class Screenplay:
    """Transforms a ProductionPlan into a list of detailed SceneSpecs."""

    def __init__(self, settings=None):
        self.settings = settings or get_settings()

    def _build_comfyui_prompt(self, scene: Scene, visual_style: str) -> ComfyUIPrompt:
        """Convert a scene's visual_prompt into a structured ComfyUI prompt."""
        positive_parts = [
            scene.visual_prompt,
            f"{visual_style} style",
            f"camera: {scene.camera_direction}",
            "masterpiece, best quality, highly detailed",
        ]
        return ComfyUIPrompt(
            positive=", ".join(positive_parts),
            width=self.settings.video_width,
            height=self.settings.video_height,
        )

    def _estimate_narration_duration(self, text: str, words_per_second: float = 2.5) -> float:
        """Estimate how long narration will take to speak."""
        if not text.strip():
            return 0.0
        word_count = len(text.split())
        return word_count / words_per_second

    def _calculate_transition_duration(self, transition_type: str) -> float:
        """Return appropriate transition duration based on type."""
        durations = {
            "cut": 0.0,
            "fade": 1.0,
            "dissolve": 1.5,
            "wipe": 0.8,
            "zoom": 1.2,
        }
        return durations.get(transition_type, 0.5)

    def expand(self, plan: ProductionPlan) -> list[SceneSpec]:
        """Expand a ProductionPlan into detailed SceneSpecs.

        Adjusts durations to ensure narration fits, and adds ComfyUI-ready prompts.

        Args:
            plan: The Director's production plan.

        Returns:
            List of SceneSpec objects ready for the generation pipeline.
        """
        specs: list[SceneSpec] = []

        for scene in plan.scenes:
            comfyui_prompt = self._build_comfyui_prompt(scene, plan.visual_style)

            # Ensure scene is long enough for narration
            narration_dur = self._estimate_narration_duration(scene.narration_text)
            duration = max(scene.duration_seconds, narration_dur + 1.0)

            transition_dur = self._calculate_transition_duration(scene.transition.value)

            # Camera direction → post-processing params
            camera_params = self._parse_camera_direction(scene.camera_direction)

            spec = SceneSpec(
                scene_number=scene.scene_number,
                description=scene.description,
                comfyui_prompt=comfyui_prompt,
                duration_seconds=duration,
                transition_type=scene.transition.value,
                transition_duration=transition_dur,
                narration_text=scene.narration_text,
                narration_start_offset=0.5,  # Small delay before narration starts
                music_mood=scene.music_mood,
                camera_direction=scene.camera_direction,
                camera_params=camera_params,
            )
            specs.append(spec)

        return specs

    def _parse_camera_direction(self, direction: str) -> dict:
        """Parse camera direction string into structured params for post-processing.

        These params can drive Ken Burns effect, zoom, pan, etc. in compose step.
        """
        direction_lower = direction.lower()
        params: dict = {"type": "static", "intensity": 0.5}

        if "pan" in direction_lower:
            params["type"] = "pan"
            if "left" in direction_lower:
                params["direction"] = "left"
            elif "right" in direction_lower:
                params["direction"] = "right"
            elif "up" in direction_lower:
                params["direction"] = "up"
            elif "down" in direction_lower:
                params["direction"] = "down"
        elif "zoom" in direction_lower:
            params["type"] = "zoom"
            params["direction"] = "out" if "out" in direction_lower else "in"
        elif "tracking" in direction_lower or "dolly" in direction_lower:
            params["type"] = "tracking"
        elif "static" in direction_lower or "still" in direction_lower:
            params["type"] = "static"
            params["intensity"] = 0.0

        return params

    def get_total_duration(self, specs: list[SceneSpec]) -> float:
        """Calculate total video duration including transitions."""
        if not specs:
            return 0.0
        total = sum(s.duration_seconds for s in specs)
        # Overlapping transitions reduce total duration
        overlap = sum(s.transition_duration for s in specs[1:])
        return total - overlap
