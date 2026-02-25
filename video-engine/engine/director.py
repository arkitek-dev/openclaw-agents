"""AI Director — the creative brain of the pipeline.

Takes a concept string and optional genre/duration parameters, calls Claude
to produce a structured ProductionPlan with scenes, tone, pacing, and style.
"""

import json
from enum import Enum
from typing import Optional

import anthropic
from pydantic import BaseModel, Field

from config import get_settings


# ── Models ────────────────────────────────────────────────────────────────────


class Transition(str, Enum):
    CUT = "cut"
    FADE = "fade"
    DISSOLVE = "dissolve"
    WIPE = "wipe"
    ZOOM = "zoom"


class Scene(BaseModel):
    """A single scene in the production plan."""

    scene_number: int
    description: str = Field(..., description="What happens in this scene narratively")
    visual_prompt: str = Field(..., description="ComfyUI-optimized image/video generation prompt")
    duration_seconds: float = Field(default=20.0, ge=1.0, le=120.0)
    transition: Transition = Transition.CUT
    narration_text: str = Field(default="", description="Voiceover text for this scene")
    music_mood: str = Field(default="ambient", description="Music mood keyword (tense, upbeat, melancholy, etc.)")
    camera_direction: str = Field(default="static", description="Camera movement (pan left, zoom in, tracking shot, static, etc.)")


class ProductionPlan(BaseModel):
    """Complete production plan output by the Director."""

    title: str
    concept: str
    tone: str = Field(..., description="Overall tone (dark, comedic, inspirational, etc.)")
    pacing: str = Field(..., description="Pacing style (fast-cut, slow-burn, rhythmic, etc.)")
    visual_style: str = Field(..., description="Art direction (cinematic, anime, watercolor, photorealistic, etc.)")
    color_palette: str = Field(default="", description="Dominant color palette description")
    music_vibe: str = Field(..., description="Overall music direction")
    target_duration_seconds: float
    scenes: list[Scene]


# ── System Prompt ─────────────────────────────────────────────────────────────

DIRECTOR_SYSTEM_PROMPT = """\
You are an AI film director. Given a concept, you produce a detailed production plan
for a short-form video. You think visually and cinematically.

Your output MUST be valid JSON matching this exact schema:
{
  "title": "string",
  "concept": "string (the original concept)",
  "tone": "string",
  "pacing": "string",
  "visual_style": "string",
  "color_palette": "string",
  "music_vibe": "string",
  "target_duration_seconds": number,
  "scenes": [
    {
      "scene_number": number,
      "description": "string — narrative description",
      "visual_prompt": "string — detailed prompt for AI video generation (include style, lighting, composition, subject, action)",
      "duration_seconds": number,
      "transition": "cut|fade|dissolve|wipe|zoom",
      "narration_text": "string — voiceover script for this scene",
      "music_mood": "string",
      "camera_direction": "string — camera movement description"
    }
  ]
}

Rules:
- visual_prompt should be richly detailed, optimized for AI image/video generation (mention style, lighting, color, composition, subject, action)
- narration_text should be natural spoken language, timed to fit the scene duration (~3 words per second)
- Scene durations should sum to approximately the target duration
- Transitions should vary for visual interest but stay cohesive
- Output ONLY the JSON object, no markdown fences, no commentary
"""


# ── Director ──────────────────────────────────────────────────────────────────


class Director:
    """Orchestrates Claude to generate a ProductionPlan from a concept."""

    def __init__(self, settings: Optional["Settings"] = None):
        self.settings = settings or get_settings()
        self.client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)

    def create_plan(
        self,
        concept: str,
        *,
        num_scenes: int = 5,
        min_duration: float | None = None,
        max_duration: float | None = None,
        genre_hint: str = "",
        visual_style_hint: str = "",
    ) -> ProductionPlan:
        """Generate a production plan from a concept.

        Args:
            concept: The video idea / story concept.
            num_scenes: Target number of scenes.
            min_duration: Min total video duration (seconds). Defaults from settings.
            max_duration: Max total video duration (seconds). Defaults from settings.
            genre_hint: Optional genre to guide the director (e.g. "horror", "comedy").
            visual_style_hint: Optional visual style override.

        Returns:
            A validated ProductionPlan.
        """
        min_dur = min_duration or self.settings.default_min_duration
        max_dur = max_duration or self.settings.default_max_duration
        target = (min_dur + max_dur) / 2

        user_prompt = f"""Create a production plan for this concept:

CONCEPT: {concept}

Parameters:
- Target duration: {target:.0f} seconds (range {min_dur}-{max_dur}s)
- Number of scenes: {num_scenes}
{f'- Genre: {genre_hint}' if genre_hint else ''}
{f'- Visual style: {visual_style_hint}' if visual_style_hint else ''}

Generate the JSON production plan now."""

        message = self.client.messages.create(
            model=self.settings.director_model,
            max_tokens=4096,
            system=DIRECTOR_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = message.content[0].text.strip()
        # Handle potential markdown fences
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        data = json.loads(raw)
        return ProductionPlan.model_validate(data)

    async def create_plan_async(
        self,
        concept: str,
        **kwargs,
    ) -> ProductionPlan:
        """Async version of create_plan using the async Anthropic client."""
        async_client = anthropic.AsyncAnthropic(api_key=self.settings.anthropic_api_key)

        min_dur = kwargs.get("min_duration") or self.settings.default_min_duration
        max_dur = kwargs.get("max_duration") or self.settings.default_max_duration
        target = (min_dur + max_dur) / 2
        num_scenes = kwargs.get("num_scenes", 5)
        genre_hint = kwargs.get("genre_hint", "")
        visual_style_hint = kwargs.get("visual_style_hint", "")

        user_prompt = f"""Create a production plan for this concept:

CONCEPT: {concept}

Parameters:
- Target duration: {target:.0f} seconds (range {min_dur}-{max_dur}s)
- Number of scenes: {num_scenes}
{f'- Genre: {genre_hint}' if genre_hint else ''}
{f'- Visual style: {visual_style_hint}' if visual_style_hint else ''}

Generate the JSON production plan now."""

        message = await async_client.messages.create(
            model=self.settings.director_model,
            max_tokens=4096,
            system=DIRECTOR_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = message.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        data = json.loads(raw)
        return ProductionPlan.model_validate(data)
