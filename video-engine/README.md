# 🎬 Video Engine

AI-powered automated video creation pipeline with an AI "director" that orchestrates story, visuals, audio, and publishing.

## Pipeline

```
Concept → Director → Screenplay → Video Gen → Audio → Compose → Publish
```

1. **Director** — Claude AI takes a concept and produces a structured production plan (tone, pacing, visual style, scenes, music vibe)
2. **Screenplay** — Breaks the plan into scene-by-scene specs: ComfyUI prompts, camera angles, durations, transitions, narration
3. **Video** — Generates video clips per scene via ComfyUI on Replicate
4. **Audio** — TTS voiceover (ElevenLabs/OpenAI), music selection, SFX
5. **Compose** — FFmpeg stitches scenes with transitions, overlays audio, exports final video
6. **Publish** — Posts to YouTube, TikTok, Instagram (stubbed)

## Quick Start

```bash
cp .env.example .env
# Fill in your API keys

pip install -e .

# Launch TUI
python main.py

# Headless mode
python main.py --headless --concept "A noir detective story about a missing cat"
```

## Project Structure

- `config/` — Pydantic settings, loads `.env`
- `engine/` — Core pipeline modules (director, screenplay, video, audio, compose, publish)
- `templates/` — Genre presets with default director parameters
- `workflows/` — ComfyUI workflow JSON templates
- `tui/` — Textual terminal UI for interactive pipeline control
- `output/` — Generated videos

## Configuration

All config via environment variables or `.env` file. See `.env.example` for all options.

Duration is configurable throughout the pipeline (default 15–30s per scene).
