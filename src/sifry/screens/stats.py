"""Statistics screen for one principle and direction.

Shows the session count, the best time per character, and a per-letter
table sorted worst-first: the current score (a weighted average of the
last training days, recent days and days with more tries counting
more — the value that biases task generation) next to lifetime totals.
"""

from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import DataTable, Footer, Header, Static

from sifry.levels import MAX_LEVEL
from sifry.principles.base import Principle
from sifry.progress import ProgressStore


class StatsScreen(Screen[None]):
    CSS = """
    #summary { padding: 1 2; }
    #empty { padding: 0 2; color: $text-muted; }
    """

    BINDINGS = [Binding("escape", "app.pop_screen", "Zpět na přehled")]

    def __init__(
        self,
        principle: Principle,
        store: ProgressStore,
        key: str,
        mode_name: str,
    ) -> None:
        super().__init__()
        self.principle = principle
        self.store = store
        self.key = key
        self.mode_name = mode_name

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(id="summary")
        yield Static(id="empty")
        table: DataTable[str] = DataTable(cursor_type="none", id="letters")
        yield table
        yield Footer()

    def on_mount(self) -> None:
        best = self.store.best_time_per_char(self.key)
        best_text = f"{best:.1f} s/znak" if best is not None else "—"
        self.query_one("#summary", Static).update(
            f"{self.principle.name} ({self.mode_name})"
            f" — úroveň {self.store.level(self.key)}/{MAX_LEVEL}"
            f" · odehraná kola: {self.store.sessions(self.key)}"
            f" · nejlepší čas: {best_text}"
        )
        table = self.query_one(DataTable)
        table.add_columns("Písmeno", "Aktuálně", "Celkově", "Pokusy", "Chyby")
        stats = {
            letter: (attempts, errors)
            for letter, (attempts, errors) in self.store.letter_stats(
                self.key
            ).items()
            if attempts
        }
        recent = self.store.letter_recent_rates(self.key)

        def sort_rate(letter: str, attempts: int, errors: int) -> float:
            return recent.get(letter, errors / attempts)

        rows = sorted(
            stats.items(),
            key=lambda item: (
                -sort_rate(item[0], *item[1]),
                -item[1][0],
                item[0],
            ),
        )
        for letter, (attempts, errors) in rows:
            current = recent.get(letter)
            table.add_row(
                letter,
                f"{current:.0%}" if current is not None else "—",
                f"{errors / attempts:.0%}",
                str(attempts),
                str(errors),
            )
        if rows:
            self.query_one("#empty", Static).update(
                "Aktuálně = vážený průměr posledních dní"
                " (novější dny a dny s více pokusy mají větší váhu)."
            )
        else:
            self.query_one("#empty", Static).update(
                "Zatím žádné statistiky — nejdřív si zatrénuj."
            )
