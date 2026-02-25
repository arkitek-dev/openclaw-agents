"""Compose module — FFmpeg-based video assembly.

Stitches scene clips together with transitions, overlays voiceover and music,
and exports the final video file.
"""

import subprocess
from pathlib import Path
from typing import Optional

import ffmpeg
from rich.console import Console

from config import get_settings
from engine.screenplay import SceneSpec

console = Console()


class VideoComposer:
    """Assembles final video from scene clips, voiceover, and music."""

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.output_dir = self.settings.output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def compose(
        self,
        specs: list[SceneSpec],
        video_clips: list[Path],
        voiceovers: dict[int, Optional[Path]],
        music_tracks: dict[int, Path] | None = None,
        project_id: str = "default",
        output_filename: str = "final.mp4",
    ) -> Path:
        """Assemble the final video from all components.

        Args:
            specs: Scene specifications (for timing/transition info).
            video_clips: Ordered list of video clip paths.
            voiceovers: Dict of scene_number → voiceover audio path.
            music_tracks: Optional dict of scene_number → music path.
            project_id: Project identifier.
            output_filename: Name of the output file.

        Returns:
            Path to the final composed video.
        """
        output_path = self.output_dir / project_id / output_filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if not video_clips:
            raise ValueError("No video clips to compose")

        # Step 1: Concatenate video clips with transitions
        concat_path = self._concatenate_clips(video_clips, specs, project_id)

        # Step 2: Mix audio tracks
        final_audio = self._mix_audio(specs, voiceovers, music_tracks, project_id)

        # Step 3: Merge video + audio
        if final_audio and final_audio.exists() and final_audio.stat().st_size > 0:
            self._merge_video_audio(concat_path, final_audio, output_path)
        else:
            # No audio — just copy the concatenated video
            import shutil
            shutil.copy2(concat_path, output_path)

        console.print(f"[bold green]✓ Final video: {output_path}[/bold green]")
        return output_path

    def _concatenate_clips(
        self,
        clips: list[Path],
        specs: list[SceneSpec],
        project_id: str,
    ) -> Path:
        """Concatenate video clips, applying transitions between them.

        Uses FFmpeg's concat demuxer for simple cuts, xfade filter for transitions.
        """
        output_path = self.output_dir / project_id / "_concat.mp4"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if len(clips) == 1:
            import shutil
            shutil.copy2(clips[0], output_path)
            return output_path

        # Check if all transitions are cuts — use simple concat
        all_cuts = all(s.transition_type == "cut" for s in specs[1:])

        if all_cuts:
            return self._simple_concat(clips, output_path)
        else:
            return self._xfade_concat(clips, specs, output_path)

    def _simple_concat(self, clips: list[Path], output_path: Path) -> Path:
        """Simple concatenation using FFmpeg concat demuxer."""
        concat_file = output_path.with_suffix(".txt")
        with open(concat_file, "w") as f:
            for clip in clips:
                f.write(f"file '{clip.resolve()}'\n")

        (
            ffmpeg
            .input(str(concat_file), format="concat", safe=0)
            .output(str(output_path), c="copy")
            .overwrite_output()
            .run(quiet=True)
        )

        concat_file.unlink(missing_ok=True)
        return output_path

    def _xfade_concat(
        self,
        clips: list[Path],
        specs: list[SceneSpec],
        output_path: Path,
    ) -> Path:
        """Concatenate with xfade transitions between clips.

        Builds an FFmpeg filter graph with xfade filters chained together.
        """
        # Map transition types to FFmpeg xfade transitions
        xfade_map = {
            "fade": "fade",
            "dissolve": "dissolve",
            "wipe": "wipeleft",
            "zoom": "zoomin",
            "cut": "fade",  # fallback
        }

        # Build FFmpeg command manually for complex filter graph
        inputs = [ffmpeg.input(str(clip)) for clip in clips]

        # For 2 clips, simple xfade
        if len(clips) == 2:
            transition = xfade_map.get(specs[1].transition_type, "fade")
            duration = specs[1].transition_duration
            offset = specs[0].duration_seconds - duration

            (
                ffmpeg
                .filter([inputs[0].video, inputs[1].video], "xfade",
                         transition=transition, duration=duration, offset=max(0, offset))
                .output(str(output_path))
                .overwrite_output()
                .run(quiet=True)
            )
            return output_path

        # For 3+ clips, build a filter chain
        # TODO: This gets complex — for now, fall back to simple concat with crossfade
        console.print("[yellow]⚠ Complex xfade chains not yet implemented, using simple concat[/yellow]")
        return self._simple_concat(clips, output_path)

    def _mix_audio(
        self,
        specs: list[SceneSpec],
        voiceovers: dict[int, Optional[Path]],
        music_tracks: dict[int, Path] | None,
        project_id: str,
    ) -> Optional[Path]:
        """Mix voiceover and music tracks into a single audio file.

        Positions each voiceover at the correct timestamp based on scene offsets.
        """
        output_path = self.output_dir / project_id / "_mixed_audio.mp3"

        # Collect valid voiceover files
        vo_files = {
            num: path for num, path in voiceovers.items()
            if path and path.exists() and path.stat().st_size > 0
        }

        if not vo_files and not music_tracks:
            return None

        # Calculate scene start times
        scene_starts: dict[int, float] = {}
        current_time = 0.0
        for spec in specs:
            scene_starts[spec.scene_number] = current_time
            current_time += spec.duration_seconds

        # For now, use the first voiceover track as the audio
        # TODO: Implement proper multi-track mixing with adelay filter
        if vo_files:
            first_vo = list(vo_files.values())[0]
            if len(vo_files) == 1:
                import shutil
                shutil.copy2(first_vo, output_path)
                return output_path

            # Multiple voiceovers — concatenate with silence gaps
            # TODO: Use FFmpeg adelay + amix for proper positioning
            console.print("[yellow]⚠ Multi-track audio mixing simplified — concatenating voiceovers[/yellow]")
            self._concat_audio(list(vo_files.values()), output_path)
            return output_path

        return None

    def _concat_audio(self, audio_files: list[Path], output_path: Path) -> None:
        """Concatenate audio files."""
        concat_file = output_path.with_suffix(".txt")
        with open(concat_file, "w") as f:
            for af in audio_files:
                f.write(f"file '{af.resolve()}'\n")

        (
            ffmpeg
            .input(str(concat_file), format="concat", safe=0)
            .output(str(output_path), acodec="libmp3lame")
            .overwrite_output()
            .run(quiet=True)
        )
        concat_file.unlink(missing_ok=True)

    def _merge_video_audio(self, video_path: Path, audio_path: Path, output_path: Path) -> None:
        """Merge a video file with an audio file."""
        video_input = ffmpeg.input(str(video_path))
        audio_input = ffmpeg.input(str(audio_path))

        (
            ffmpeg
            .output(video_input.video, audio_input.audio, str(output_path),
                     vcodec="copy", acodec="aac", shortest=None)
            .overwrite_output()
            .run(quiet=True)
        )
