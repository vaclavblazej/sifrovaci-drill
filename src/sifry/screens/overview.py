"""Overview screen: list of principles with progress, entry to training.

The screen shows one training direction at a time — ``m`` switches
between luštění (decoding, default) and šifrování (encoding). Levels,
manual adjustments and resets all apply to the active direction.
"""

from pathlib import Path

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.coordinate import Coordinate
from textual.screen import ModalScreen, Screen
from textual.widgets import Button, DataTable, Footer, Header, Label, Static

from sifry.levels import MAX_LEVEL
from sifry.principles import PRINCIPLES
from sifry.progress import ProgressStore, encode_key
from sifry.settings import Settings, save_settings

PROGRESS_BAR_WIDTH = 20

MODE_NAMES = {"lusteni": "luštění", "sifrovani": "šifrování"}


def progress_bar(level: int) -> str:
    filled = round(PROGRESS_BAR_WIDTH * (level - 1) / (MAX_LEVEL - 1))
    return "█" * filled + "░" * (PROGRESS_BAR_WIDTH - filled)


class ConfirmResetScreen(ModalScreen[bool]):
    """Confirmation dialog for resetting a principle's progress."""

    CSS = """
    ConfirmResetScreen { align: center middle; }
    #dialog { width: auto; height: auto; padding: 1 2; border: thick $primary; background: $surface; }
    #buttons { height: auto; align-horizontal: center; }
    Button { margin: 1 2 0 2; }
    """

    def __init__(self, principle_name: str, mode_name: str) -> None:
        super().__init__()
        self.principle_name = principle_name
        self.mode_name = mode_name

    def compose(self) -> ComposeResult:
        with Static(id="dialog"):
            yield Label(
                f"Opravdu vynulovat postup ({self.mode_name})"
                f" v principu „{self.principle_name}“?"
            )
            with Horizontal(id="buttons"):
                yield Button("Ano", variant="error", id="yes")
                yield Button("Ne", variant="primary", id="no")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "yes")


class OverviewScreen(Screen[None]):
    BINDINGS = [
        Binding("m", "toggle_mode", "Luštění/šifrování"),
        Binding("plus,+", "level_up", "Úroveň +"),
        Binding("minus,-", "level_down", "Úroveň −"),
        Binding("r", "reset", "Vynulovat"),
        Binding("s", "stats", "Statistiky"),
        Binding("n", "settings", "Nastavení"),
        Binding("q", "app.quit", "Konec"),
    ]

    def __init__(
        self,
        store: ProgressStore,
        settings: Settings,
        settings_path: Path | None = None,
    ) -> None:
        super().__init__()
        self.store = store
        self.settings = settings
        self.settings_path = settings_path
        self.mode = "lusteni"

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(id="overall")
        table: DataTable[str] = DataTable(cursor_type="row", id="principles")
        yield table
        yield Footer()

    def on_mount(self) -> None:
        table = self.query_one(DataTable)
        table.add_columns("Princip", "Úroveň", "Postup", "Stav")
        self.refresh_table()
        table.focus()

    def on_screen_resume(self) -> None:
        self.refresh_table()

    def _trainable(self, principle) -> bool:
        if not principle.implemented:
            return False
        return self.mode == "lusteni" or principle.encodable

    def _key(self, principle_id: str) -> str:
        if self.mode == "sifrovani":
            return encode_key(principle_id)
        return principle_id

    def refresh_table(self) -> None:
        table = self.query_one(DataTable)
        row = table.cursor_row
        table.clear()
        for principle in PRINCIPLES.values():
            level = self.store.level(self._key(principle.id))
            if not principle.implemented:
                status = "připravuje se"
            elif not self._trainable(principle):
                status = "jen luštění"
            else:
                status = ""
            table.add_row(
                principle.name,
                f"{level}/{MAX_LEVEL}",
                progress_bar(level),
                status,
                key=principle.id,
            )
        table.move_cursor(row=row)
        keys = [
            self._key(p.id) for p in PRINCIPLES.values() if self._trainable(p)
        ]
        overall = self.store.overall_percent(keys)
        self.query_one("#overall", Static).update(
            f" Režim: [bold]{MODE_NAMES[self.mode]}[/] (přepnout: m)"
            f" · celkový postup: {overall:.0f} %"
            f" (počítá se z dostupných principů)"
        )

    def _selected_principle_id(self) -> str | None:
        table = self.query_one(DataTable)
        if table.row_count == 0:
            return None
        coordinate = Coordinate(table.cursor_row, 0)
        return table.coordinate_to_cell_key(coordinate).row_key.value

    def action_toggle_mode(self) -> None:
        self.mode = "sifrovani" if self.mode == "lusteni" else "lusteni"
        self.refresh_table()

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        principle_id = event.row_key.value
        if principle_id is None:
            return
        principle = PRINCIPLES[principle_id]
        if not principle.implemented:
            self.notify(f"{principle.name}: připravuje se", severity="warning")
            return
        if not self._trainable(principle):
            self.notify(
                f"{principle.name}: šifrování nelze trénovat (jen luštění)",
                severity="warning",
            )
            return
        from sifry.screens.training import TrainingScreen

        self.app.push_screen(
            TrainingScreen(principle, self.store, self.settings, self.mode)
        )

    def action_level_up(self) -> None:
        self._bump_level(+1)

    def action_level_down(self) -> None:
        self._bump_level(-1)

    def _bump_level(self, delta: int) -> None:
        principle_id = self._selected_principle_id()
        if principle_id:
            key = self._key(principle_id)
            self.store.set_level(key, self.store.level(key) + delta)
            self.refresh_table()

    def action_reset(self) -> None:
        principle_id = self._selected_principle_id()
        if principle_id is None:
            return

        def on_confirm(confirmed: bool | None) -> None:
            if confirmed:
                self.store.reset(self._key(principle_id))
                self.refresh_table()

        self.app.push_screen(
            ConfirmResetScreen(
                PRINCIPLES[principle_id].name, MODE_NAMES[self.mode]
            ),
            on_confirm,
        )

    def action_stats(self) -> None:
        principle_id = self._selected_principle_id()
        if principle_id is None:
            return
        from sifry.screens.stats import StatsScreen

        self.app.push_screen(
            StatsScreen(
                PRINCIPLES[principle_id],
                self.store,
                self._key(principle_id),
                MODE_NAMES[self.mode],
            )
        )

    def action_settings(self) -> None:
        from sifry.screens.settings import SettingsScreen

        def on_close(new_settings: Settings | None) -> None:
            if new_settings is not None:
                self.settings.session_tasks = new_settings.session_tasks
                self.settings.min_accuracy = new_settings.min_accuracy
                save_settings(self.settings, self.settings_path)
                self.notify("Nastavení uloženo")

        self.app.push_screen(SettingsScreen(self.settings), on_close)
