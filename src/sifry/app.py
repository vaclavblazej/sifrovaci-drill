"""The Textual application."""

from pathlib import Path

from textual.app import App

from sifry.principles import PRINCIPLES
from sifry.progress import ProgressStore
from sifry.screens.overview import OverviewScreen
from sifry.settings import Settings, load_settings
from sifry.settings import default_path as default_settings_path
from sifry.words import indexed_words


class SifryApp(App[None]):
    TITLE = "Šifrovací principy"

    def __init__(
        self,
        store: ProgressStore | None = None,
        settings: Settings | None = None,
        settings_path: Path | None = None,
    ) -> None:
        super().__init__()
        self.store = store or ProgressStore()
        self.settings_path = settings_path or default_settings_path()
        self.settings = settings or load_settings(self.settings_path)

    def on_mount(self) -> None:
        # Pre-process the dictionary for every principle's letter order,
        # so the first training session starts without a hiccup.
        for principle in PRINCIPLES.values():
            if principle.implemented:
                indexed_words(principle.letter_order)
        self.push_screen(
            OverviewScreen(self.store, self.settings, self.settings_path)
        )
