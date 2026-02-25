"""Video Engine — entry point.

Launches the TUI for interactive use or runs headless for scripted pipelines.

Usage:
    python main.py                          # Launch TUI
    python main.py --headless --concept "..." # Headless mode
    python main.py --headless --concept "..." --genre horror --scenes 8
"""

import argparse
import asyncio
import sys
from pathlib import Path

from rich.console import Console

from config import get_settings

console = Console()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Video Engine")
    parser.add_argument("--headless", action="store_true", help="Run without TUI")
    parser.add_argument("--concept", type=str, help="Video concept (required in headless mode)")
    parser.add_argument("--genre", type=str, default="", help="Genre preset name")
    parser.add_argument("--scenes", type=int, default=5, help="Number of scenes")
    parser.add_argument("--min-duration", type=float, help="Min duration in seconds")
    parser.add_argument("--max-duration", type=float, help="Max duration in seconds")
    parser.add_argument("--output", type=str, help="Output filename")
    parser.add_argument("--skip-publish", action="store_true", help="Skip publishing step")
    return parser.parse_args()


async def run_headless(args: argparse.Namespace) -> None:
    """Run the full pipeline in headless mode."""
    from engine.audio import AudioEngine
    from engine.compose import VideoComposer
    from engine.director import Director
    from engine.screenplay import Screenplay
    from engine.video import VideoGenerator
    from templates.genres import GENRES

    settings = get_settings()

    # Apply genre preset if specified
    genre_hint = ""
    visual_style_hint = ""
    if args.genre and args.genre in GENRES:
        preset = GENRES[args.genre]
        genre_hint = preset.tone
        visual_style_hint = preset.visual_style
        console.print(f"[cyan]Using genre preset: {preset.name}[/cyan]")

    # Step 1: Director
    console.print("[bold cyan]Step 1/5: Directing...[/bold cyan]")
    director = Director(settings)
    plan = await director.create_plan_async(
        concept=args.concept,
        num_scenes=args.scenes,
        min_duration=args.min_duration,
        max_duration=args.max_duration,
        genre_hint=genre_hint,
        visual_style_hint=visual_style_hint,
    )
    console.print(f"[green]✓ Plan: {plan.title} — {len(plan.scenes)} scenes[/green]")

    # Step 2: Screenplay
    console.print("[bold cyan]Step 2/5: Expanding screenplay...[/bold cyan]")
    screenplay = Screenplay(settings)
    specs = screenplay.expand(plan)
    total_dur = screenplay.get_total_duration(specs)
    console.print(f"[green]✓ Screenplay: {total_dur:.1f}s across {len(specs)} scenes[/green]")

    # Step 3: Video generation
    console.print("[bold cyan]Step 3/5: Generating video clips...[/bold cyan]")
    video_gen = VideoGenerator(settings)
    project_id = plan.title.lower().replace(" ", "_")[:30]
    clips = await video_gen.generate_all_scenes(specs, project_id=project_id)
    console.print(f"[green]✓ Generated {len(clips)} clips[/green]")

    # Step 4: Audio
    console.print("[bold cyan]Step 4/5: Generating audio...[/bold cyan]")
    audio_engine = AudioEngine(settings)
    voiceovers = await audio_engine.generate_all_voiceovers(specs, project_id=project_id)
    console.print(f"[green]✓ Generated {sum(1 for v in voiceovers.values() if v)} voiceovers[/green]")

    # Step 5: Compose
    console.print("[bold cyan]Step 5/5: Composing final video...[/bold cyan]")
    composer = VideoComposer(settings)
    output_filename = args.output or f"{project_id}.mp4"
    final_path = composer.compose(
        specs=specs,
        video_clips=clips,
        voiceovers=voiceovers,
        project_id=project_id,
        output_filename=output_filename,
    )

    console.print(f"\n[bold green]🎬 Done! Final video: {final_path}[/bold green]")


def main() -> None:
    args = parse_args()

    if args.headless:
        if not args.concept:
            console.print("[red]--concept is required in headless mode[/red]")
            sys.exit(1)
        asyncio.run(run_headless(args))
    else:
        from tui.app import run_tui
        run_tui()


if __name__ == "__main__":
    main()
