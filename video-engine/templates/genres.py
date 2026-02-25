"""Genre presets — predefined director parameters for common video styles.

Each preset provides sensible defaults for tone, pacing, visual style, etc.
so users can quickly generate genre-appropriate content.
"""

from pydantic import BaseModel, Field


class GenrePreset(BaseModel):
    """A genre preset with default director parameters."""

    name: str
    description: str
    tone: str
    pacing: str
    visual_style: str
    color_palette: str
    music_vibe: str
    default_scene_count: int = 5
    min_duration: float = 15.0
    max_duration: float = 30.0
    negative_prompt_extras: str = ""
    system_prompt_addon: str = Field(
        default="",
        description="Extra instructions appended to the director's system prompt",
    )


GENRES: dict[str, GenrePreset] = {
    "horror": GenrePreset(
        name="Horror",
        description="Dark, atmospheric horror with tension and dread",
        tone="dark, ominous, unsettling",
        pacing="slow-burn with sudden jumps",
        visual_style="cinematic horror, dark lighting, deep shadows, desaturated",
        color_palette="dark blues, blacks, sickly greens, blood red accents",
        music_vibe="ambient dread, dissonant strings, low drones",
        negative_prompt_extras="bright, cheerful, cartoon, anime",
        system_prompt_addon="Focus on building tension. Use shadows and negative space. Reveal threats gradually.",
    ),
    "comedy": GenrePreset(
        name="Comedy",
        description="Light, funny, snappy comedic content",
        tone="humorous, witty, playful",
        pacing="fast-cut, punchy timing",
        visual_style="bright, vivid colors, slightly exaggerated, clean",
        color_palette="warm saturated colors, bright backgrounds",
        music_vibe="upbeat, quirky, playful instruments",
        negative_prompt_extras="dark, gloomy, horror, scary",
        system_prompt_addon="Prioritize comedic timing. Use visual gags where possible. Keep it snappy.",
    ),
    "educational": GenrePreset(
        name="Educational",
        description="Clear, informative explainer-style content",
        tone="authoritative yet approachable, clear",
        pacing="measured, steady with emphasis beats",
        visual_style="clean, infographic-inspired, professional",
        color_palette="blues, whites, accent colors for emphasis",
        music_vibe="light background, non-distracting, ambient electronic",
        default_scene_count=6,
        system_prompt_addon="Structure content logically. Use visual metaphors to explain concepts. Each scene should teach one key idea.",
    ),
    "cinematic": GenrePreset(
        name="Cinematic",
        description="High-production-value cinematic storytelling",
        tone="dramatic, epic, emotionally resonant",
        pacing="rhythmic, building to climax",
        visual_style="cinematic, anamorphic, film grain, dramatic lighting",
        color_palette="teal and orange, rich contrast, cinematic color grading",
        music_vibe="orchestral, sweeping, emotional crescendos",
        min_duration=20.0,
        max_duration=45.0,
        system_prompt_addon="Think like a film director. Every shot should be intentional. Build emotional arcs.",
    ),
    "vlog": GenrePreset(
        name="Vlog",
        description="Personal, casual vlog-style content",
        tone="casual, conversational, authentic",
        pacing="natural, conversational flow",
        visual_style="natural lighting, handheld feel, warm tones",
        color_palette="warm naturals, soft focus backgrounds",
        music_vibe="lo-fi beats, acoustic, chill background",
        system_prompt_addon="Keep it real and relatable. Narration should feel like talking to a friend.",
    ),
    "documentary": GenrePreset(
        name="Documentary",
        description="Factual, investigative documentary style",
        tone="serious, investigative, thoughtful",
        pacing="deliberate, building understanding",
        visual_style="photorealistic, natural, archival feel",
        color_palette="muted earth tones, desaturated",
        music_vibe="subtle piano, ambient pads, minimal",
        default_scene_count=7,
        min_duration=25.0,
        max_duration=60.0,
        system_prompt_addon="Present information objectively. Use establishing shots. Build narrative through evidence.",
    ),
    "anime": GenrePreset(
        name="Anime",
        description="Anime-inspired visual storytelling",
        tone="dramatic, expressive, dynamic",
        pacing="dynamic with dramatic pauses",
        visual_style="anime, cel-shaded, vibrant, dynamic poses, speed lines",
        color_palette="vibrant saturated colors, dramatic lighting",
        music_vibe="J-rock, orchestral anime OST, dramatic",
        negative_prompt_extras="photorealistic, western cartoon, 3D render",
        system_prompt_addon="Use anime visual conventions: dramatic close-ups, speed lines, reaction shots, dynamic angles.",
    ),
}
