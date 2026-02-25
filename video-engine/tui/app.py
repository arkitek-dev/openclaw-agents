"""Textual-based terminal UI for the video engine.

Shows pipeline progress, lets you review scenes, regenerate individual shots,
approve the final cut, and publish.
"""

from pathlib import Path

from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import (
    Button,
    Footer,
    Header,
    Input,
    Label,
    ListView,
    ListItem,
    ProgressBar,
    RichLog,
    Static,
)

from config import get_settings
from engine.director import Director, ProductionPlan
from engine.screenplay import Screenplay, SceneSpec


class SceneItem(ListItem):
    """A scene entry in the scene list."""

    def __init__(self, spec: SceneSpec) -> None:
        super().__init__()
        self.spec = spec

    def compose(self) -> ComposeResult:
        yield Label(f"Scene {self.spec.scene_number}: {self.spec.description[:60]}...")


class VideoEngineApp(App):
    """Main TUI application for the video engine pipeline."""

    CSS = """
    #concept-input { width: 100%; }
    #main-container { height: 1fr; }
    #scene-list { width: 40; min-width: 30; }
    #scene-detail { width: 1fr; }
    #log-panel { height: 12; }
    #progress-bar { width: 100%; }
    .pipeline-btn { margin: 0 1; }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("g", "generate", "Generate Plan"),
        ("r", "regenerate_scene", "Regen Scene"),
        ("p", "publish", "Publish"),
    ]

    def __init__(self):
        super().__init__()
        self.settings = get_settings()
        self.director = Director(self.settings)
        self.screenplay = Screenplay(self.settings)
        self.plan: ProductionPlan | None = None
        self.specs: list[SceneSpec] = []

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with Vertical():
            with Horizontal():
                yield Input(placeholder="Enter your video concept...", id="concept-input")
                yield Button("🎬 Direct", id="btn-direct", variant="primary", classes="pipeline-btn")
                yield Button("🎥 Generate", id="btn-generate", variant="success", classes="pipeline-btn")
                yield Button("📤 Publish", id="btn-publish", variant="warning", classes="pipeline-btn")

            yield ProgressBar(id="progress-bar", total=100, show_eta=True)

            with Horizontal(id="main-container"):
                yield ListView(id="scene-list")
                yield RichLog(id="scene-detail", highlight=True, markup=True)

            yield RichLog(id="log-panel", highlight=True, markup=True, max_lines=200)

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-direct":
            self.action_generate()
        elif event.button.id == "btn-generate":
            self.run_pipeline()
        elif event.button.id == "btn-publish":
            self.action_publish()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if isinstance(event.item, SceneItem):
            self._show_scene_detail(event.item.spec)

    def _show_scene_detail(self, spec: SceneSpec) -> None:
        detail = self.query_one("#scene-detail", RichLog)
        detail.clear()
        detail.write(f"[bold]Scene {spec.scene_number}[/bold]")
        detail.write(f"\n[cyan]Description:[/cyan] {spec.description}")
        detail.write(f"\n[cyan]Duration:[/cyan] {spec.duration_seconds}s")
        detail.write(f"\n[cyan]Transition:[/cyan] {spec.transition_type} ({spec.transition_duration}s)")
        detail.write(f"\n[cyan]Camera:[/cyan] {spec.camera_direction}")
        detail.write(f"\n[cyan]Music mood:[/cyan] {spec.music_mood}")
        detail.write(f"\n\n[yellow]Narration:[/yellow]\n{spec.narration_text}")
        detail.write(f"\n\n[green]Visual Prompt:[/green]\n{spec.comfyui_prompt.positive}")
        detail.write(f"\n\n[red]Negative:[/red]\n{spec.comfyui_prompt.negative}")

    def _log(self, message: str) -> None:
        self.query_one("#log-panel", RichLog).write(message)

    @work(thread=True)
    def action_generate(self) -> None:
        """Generate a production plan from the concept input."""
        concept_input = self.query_one("#concept-input", Input)
        concept = concept_input.value.strip()

        if not concept:
            self._log("[red]Please enter a concept first![/red]")
            return

        self._log(f"[cyan]Directing: {concept}[/cyan]")
        progress = self.query_one("#progress-bar", ProgressBar)
        progress.update(progress=10)

        try:
            self.plan = self.director.create_plan(concept)
            progress.update(progress=50)
            self._log(f"[green]✓ Plan created: {self.plan.title} ({len(self.plan.scenes)} scenes)[/green]")

            self.specs = self.screenplay.expand(self.plan)
            progress.update(progress=70)

            # Populate scene list
            scene_list = self.query_one("#scene-list", ListView)
            scene_list.clear()
            for spec in self.specs:
                scene_list.append(SceneItem(spec))

            total_dur = self.screenplay.get_total_duration(self.specs)
            self._log(f"[green]✓ Screenplay expanded: {total_dur:.1f}s total[/green]")
            progress.update(progress=100)

        except Exception as e:
            self._log(f"[red]Error: {e}[/red]")
            progress.update(progress=0)

    @work(thread=True)
    def run_pipeline(self) -> None:
        """Run the full generation pipeline (video + audio + compose)."""
        if not self.specs:
            self._log("[red]Generate a plan first![/red]")
            return

        self._log("[cyan]Starting full pipeline...[/cyan]")
        self._log("[yellow]⚠ Video/audio generation requires valid API keys[/yellow]")
        # TODO: Wire up VideoGenerator, AudioEngine, VideoComposer
        self._log("[yellow]Pipeline execution not yet wired — use individual modules directly[/yellow]")

    def action_regenerate_scene(self) -> None:
        """Regenerate the currently selected scene."""
        self._log("[yellow]Scene regeneration not yet implemented[/yellow]")

    def action_publish(self) -> None:
        """Publish the final video."""
        self._log("[yellow]Publishing not yet implemented in TUI[/yellow]")


def run_tui() -> None:
    """Launch the TUI application."""
    app = VideoEngineApp()
    app.run()
