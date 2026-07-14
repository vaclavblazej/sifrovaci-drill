"""Settings dialog: session length and required accuracy."""

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select, Static

from sifry.settings import (
    MIN_ACCURACY_CHOICES,
    SESSION_TASKS_CHOICES,
    Settings,
)


class SettingsScreen(ModalScreen[Settings | None]):
    """Returns the new settings, or None when cancelled."""

    CSS = """
    SettingsScreen { align: center middle; }
    #dialog { width: 60; height: auto; padding: 1 2; border: thick $primary; background: $surface; }
    Label { margin-top: 1; }
    #buttons { height: auto; align-horizontal: center; }
    Button { margin: 1 2 0 2; }
    """

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings

    def compose(self) -> ComposeResult:
        with Static(id="dialog"):
            yield Label("Počet úloh v kole:")
            yield Select(
                [(str(n), n) for n in SESSION_TASKS_CHOICES],
                value=self.settings.session_tasks,
                allow_blank=False,
                id="session-tasks",
            )
            yield Label("Úspěšnost potřebná k postupu:")
            yield Select(
                [(f"{a:.0%}", a) for a in MIN_ACCURACY_CHOICES],
                value=self.settings.min_accuracy,
                allow_blank=False,
                id="min-accuracy",
            )
            with Horizontal(id="buttons"):
                yield Button("Uložit", variant="primary", id="save")
                yield Button("Zrušit", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "save":
            self.dismiss(None)
            return
        session_tasks = self.query_one("#session-tasks", Select).value
        min_accuracy = self.query_one("#min-accuracy", Select).value
        assert isinstance(session_tasks, int) and isinstance(min_accuracy, float)
        self.dismiss(
            Settings(session_tasks=session_tasks, min_accuracy=min_accuracy)
        )
