"""Training session screen: solve a session of tasks, then a summary
that either promotes to the next level or asks to try again.

Two directions: ``lusteni`` (default) shows the encoded task and the
user types the plain text; ``sifrovani`` shows the plain word and the
user types the encoding. Each direction has its own progress entry.

Single-word luštění tasks grade themselves the moment the typed answer
reaches the target length — no Enter needed (a stray Enter on an empty
input is ignored). Sentence tasks (late MIX levels draw several words)
and the šifrování direction keep Enter to confirm, because their input
length isn't a reliable completion signal.

The header line names the level kind (nové písmeno / procvičování /
opakování / slabá místa) and its focus letters. A "nové písmeno" level
opens with an intro card: the new letter with its encoding next to the
already-learned letters easiest to confuse with it; the first task (and
its timer) starts only on Enter.

After a wrong answer the session pauses on the reveal — the next task
(and its timer) starts only on Enter, so studying the correct solution
doesn't eat into the next task's time.
"""

from time import monotonic

from rich.columns import Columns
from rich.console import Group, RenderableType
from rich.panel import Panel
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Footer, Header, Input, Static

from sifry.alphabet import normalize
from sifry.levels import (
    KIND_NAMES,
    MAX_LEVEL,
    LevelKind,
    level_spec,
    make_session,
    weak_letters,
)
from sifry.principles.base import Principle
from sifry.progress import ProgressStore, encode_key
from sifry.settings import Settings

# Typing an encoding takes longer than typing plain text, so the
# per-character limit is scaled up in the šifrování direction.
ENCODE_TIME_FACTOR = 2.0

MODE_NAMES = {"lusteni": "luštění", "sifrovani": "šifrování"}


def needs_enter(mode: str, answer: str) -> bool:
    """Whether the task is confirmed with Enter.

    A single plain word auto-submits at the target length; sentences and
    typed encodings vary in length, so they keep Enter.
    """
    return mode == "sifrovani" or " " in answer


class TrainingScreen(Screen[None]):
    CSS = """
    #info { padding: 1 2 0 2; color: $text-muted; }
    #task { padding: 1 2; text-style: bold; }
    #status { padding: 0 2; color: $text-muted; }
    #feedback { padding: 1 2; min-height: 3; }
    Input { margin: 0 2; }
    """

    BINDINGS = [Binding("escape", "app.pop_screen", "Zpět na přehled")]

    def __init__(
        self,
        principle: Principle,
        store: ProgressStore,
        settings: Settings | None = None,
        mode: str = "lusteni",
    ) -> None:
        super().__init__()
        self.principle = principle
        self.store = store
        self.settings = settings or Settings()
        self.mode = mode
        self.key = (
            encode_key(principle.id) if mode == "sifrovani" else principle.id
        )
        self.finished = False
        self.intro = False

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(id="info")
        yield Static(id="task")
        yield Static(id="status")
        yield Input(placeholder="Napiš řešení a potvrď Enterem…", id="answer")
        yield Static(id="feedback")
        yield Footer()

    def on_mount(self) -> None:
        self.start_session()
        self.set_interval(0.1, self.update_status)

    @property
    def time_limit(self) -> float:
        factor = ENCODE_TIME_FACTOR if self.mode == "sifrovani" else 1.0
        return self.spec.max_time_per_char * factor

    def start_session(self) -> None:
        self.spec = level_spec(
            self.store.level(self.key),
            self.principle.letter_order,
            self.settings.min_accuracy,
        )
        weights = self.store.letter_weights(self.key)
        self.tasks = make_session(
            self.spec,
            weights=weights,
            tasks=self.settings.session_tasks,
        )
        self.index = 0
        self.correct = 0
        self.total_time = 0.0
        self.total_chars = 0
        self.finished = False
        self.paused = False
        self.intro = self.spec.kind is LevelKind.NEW
        sentences = (
            f" · věty po {self.spec.task_words} slovech"
            if self.spec.task_words > 1
            else ""
        )
        self.query_one("#info", Static).update(
            f"{self.principle.name} ({MODE_NAMES[self.mode]})"
            f" — úroveň {self.spec.level}/{MAX_LEVEL}"
            f" · {self._kind_text(weights)}{sentences}"
            f" · písmena: {self.spec.letters}"
            f" · limit: {self.time_limit:.1f} s/znak"
        )
        self.query_one("#feedback", Static).update("")
        if self.intro:
            self.show_intro()
        else:
            self.show_task()

    def _kind_text(self, weights: dict[str, float]) -> str:
        """Level-kind label with the letters the level focuses on."""
        focus = self.spec.focus_letters
        if self.spec.kind is LevelKind.WEAK:
            focus = weak_letters(weights, self.spec.letters)
        label = KIND_NAMES[self.spec.kind]
        if focus:
            label += f" ({', '.join(focus)})"
        return label

    def _letter_panel(self, letter: str, new: bool) -> RenderableType:
        """The letter with its encoding, as shown on the intro card."""
        if self.mode == "sifrovani":
            encoded: RenderableType = self.principle.encode(letter)
        else:
            encoded = self.principle.render(letter)
        return Panel(
            encoded,
            title=f"[bold]{letter.upper()}[/]",
            border_style="green" if new else "dim",
            expand=False,
        )

    def show_intro(self) -> None:
        """Intro card of a "nové písmeno" level: each new letter with
        its encoding, next to the most easily confused learned letters."""
        learned = "".join(
            c for c in self.spec.letters if c not in self.spec.new_letters
        )
        parts: list[RenderableType] = []
        for letter in self.spec.new_letters:
            confusable = self.principle.confusable_with(letter, learned)
            label = f"Nové písmeno: [bold green]{letter.upper()}[/]"
            if confusable:
                label += " — pozor na záměnu s podobnými (vpravo):"
            parts.append(Text.from_markup(label))
            panels = [self._letter_panel(letter, new=True)]
            panels += [self._letter_panel(c, new=False) for c in confusable]
            parts.append(Columns(panels, padding=(0, 2)))
        self.query_one("#task", Static).update(Group(*parts))
        self.query_one("#status", Static).update("")
        self.query_one("#feedback", Static).update(
            "Prohlédni si nové písmeno a potvrď Enterem — pak začne kolo."
        )
        answer_input = self.query_one(Input)
        answer_input.value = ""
        answer_input.focus()

    def show_task(self) -> None:
        task = self.tasks[self.index]
        if self.mode == "sifrovani":
            shown = task.display
        else:
            shown = self.principle.render(task.answer)
        self.query_one("#task", Static).update(shown)
        answer_input = self.query_one(Input)
        answer_input.value = ""
        answer_input.placeholder = (
            "Napiš řešení a potvrď Enterem…"
            if needs_enter(self.mode, task.answer)
            else "Napiš řešení — potvrdí se samo…"
        )
        answer_input.focus()
        self.task_start = monotonic()

    def update_status(self) -> None:
        if self.finished or self.paused or self.intro:
            return
        elapsed = monotonic() - self.task_start
        self.query_one("#status", Static).update(
            f"Úloha {self.index + 1}/{len(self.tasks)} · {elapsed:.1f} s"
        )

    def check_answer(self, value: str) -> tuple[bool, str]:
        """Whether ``value`` solves the current task, and the reveal text."""
        task = self.tasks[self.index]
        if self.mode == "sifrovani":
            expected = self.principle.normalize_encoded(
                self.principle.encode(task.answer)
            )
            return self.principle.normalize_encoded(value) == expected, expected
        return normalize(value) == task.answer, task.display

    def on_input_changed(self, event: Input.Changed) -> None:
        if self.finished or self.paused or self.intro:
            return
        task = self.tasks[self.index]
        if needs_enter(self.mode, task.answer):
            return
        if len(normalize(event.value)) >= len(task.answer):
            self.grade(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if self.finished:
            self.start_session()  # Enter after the summary starts a new round
            return
        if self.intro:
            self.intro = False
            self.query_one("#feedback", Static).update("")
            self.show_task()
            return
        if self.paused:
            self.paused = False
            self.advance()
            return
        task = self.tasks[self.index]
        if not needs_enter(self.mode, task.answer) and not event.value:
            return  # auto-graded task: a stray Enter must not count as a try
        self.grade(event.value)

    def grade(self, value: str) -> None:
        elapsed = monotonic() - self.task_start
        task = self.tasks[self.index]
        self.total_time += elapsed
        self.total_chars += len(task.answer)
        correct, reveal = self.check_answer(value)
        self.store.record_letters(self.key, task.answer, correct)
        feedback = self.query_one("#feedback", Static)
        if correct:
            self.correct += 1
            feedback.update(f"[green]✓ správně[/] ({elapsed:.1f} s)")
            self.advance()
        else:
            # Pause on the reveal; the wrong answer stays in the input
            # for comparison and Enter moves on.
            feedback.update(
                f"[red]✗ špatně[/] — správně: [bold]{reveal}[/]"
                f"\nEnter = pokračovat"
            )
            self.paused = True

    def advance(self) -> None:
        self.index += 1
        if self.index >= len(self.tasks):
            self.finish_session()
        else:
            self.show_task()

    def finish_session(self) -> None:
        self.finished = True
        accuracy = self.correct / len(self.tasks)
        time_per_char = self.total_time / max(1, self.total_chars)
        promoted = (
            accuracy >= self.spec.min_accuracy
            and time_per_char <= self.time_limit
            and self.spec.level < MAX_LEVEL
        )
        self.store.record_session(self.key, promoted, time_per_char, accuracy)
        summary = (
            f"Konec kola — úspěšnost {accuracy:.0%},"
            f" průměr {time_per_char:.1f} s/znak"
            f" (limit {self.time_limit:.1f} s)."
        )
        if promoted:
            summary += (
                f"\n[green bold]Postup na úroveň"
                f" {self.store.level(self.key)}![/]"
            )
        else:
            summary += "\nPro postup je potřeba splnit úspěšnost i čas — zkus to znovu."
        self.query_one("#task", Static).update(summary)
        self.query_one("#status", Static).update("")
        self.query_one("#feedback", Static).update(
            "Enter = další kolo · Esc = zpět na přehled"
        )
        self.query_one(Input).value = ""
