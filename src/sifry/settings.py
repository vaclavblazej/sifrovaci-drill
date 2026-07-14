"""User settings, stored next to the progress file.

Only training parameters live here: how many tasks make a session and
the accuracy required for promotion. Everything else stays a pure
function of the level.
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import platformdirs

SESSION_TASKS_CHOICES = (5, 10, 15, 20)
MIN_ACCURACY_CHOICES = (0.8, 0.9, 1.0)


def default_path() -> Path:
    return Path(platformdirs.user_data_dir("sifry")) / "settings.json"


@dataclass
class Settings:
    session_tasks: int = 10
    min_accuracy: float = 0.9

    def sanitized(self) -> "Settings":
        return Settings(
            session_tasks=self.session_tasks
            if self.session_tasks in SESSION_TASKS_CHOICES
            else 10,
            min_accuracy=self.min_accuracy
            if self.min_accuracy in MIN_ACCURACY_CHOICES
            else 0.9,
        )


def load_settings(path: Path | None = None) -> Settings:
    path = path or default_path()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return Settings(
            session_tasks=int(raw.get("session_tasks", 10)),
            min_accuracy=float(raw.get("min_accuracy", 0.9)),
        ).sanitized()
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return Settings()


def save_settings(settings: Settings, path: Path | None = None) -> None:
    path = path or default_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(asdict(settings), ensure_ascii=False, indent=2), encoding="utf-8"
    )
