"""Persistent per-principle progress.

Stored as JSON in the platform user data directory, e.g.
``~/.local/share/sifry/progress.json``. The level can be changed or
reset manually from the overview screen.

Entries are keyed by principle id; the šifrování (encode) direction is
tracked separately under ``"<id>#sifrovani"``. Besides the level, each
entry keeps per-letter attempt/error counts twice: lifetime totals
(``letters``, for the statistics screen) and per-day buckets
(``letters_daily``). A letter's *current* score is a weighted average
over the last few training days — days weigh by their attempt counts,
skewed toward the most recent ones — so old mistakes fade out while
fresh ones bias task generation immediately.

An unreadable progress file is set aside as ``progress.json.corrupt``
instead of being silently overwritten by the next save.
"""

import json
import shutil
from datetime import date
from pathlib import Path

import platformdirs

from sifry.levels import MAX_LEVEL

ENCODE_SUFFIX = "#sifrovani"
WEAK_LETTER_BOOST = 3.0  # weight = 1 + boost * error rate
RECENT_DAYS = 10  # training days that make up the current letter score
RECENCY_DECAY = 0.8  # day weight multiplier per step into the past
MAX_DAY_BUCKETS = 60  # older day buckets are pruned on write


def default_path() -> Path:
    return Path(platformdirs.user_data_dir("sifry")) / "progress.json"


def encode_key(principle_id: str) -> str:
    """Progress key for the šifrování direction of a principle."""
    return principle_id + ENCODE_SUFFIX


class ProgressStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_path()
        self._data: dict[str, dict] = {}
        self._load()

    def _load(self) -> None:
        try:
            text = self.path.read_text(encoding="utf-8")
        except OSError:
            self._data = {}
            return
        try:
            raw = json.loads(text)
            principles = raw.get("principles", {})
            if not isinstance(principles, dict):
                raise TypeError("'principles' is not an object")
            self._data = dict(principles)
        except (json.JSONDecodeError, AttributeError, TypeError):
            shutil.copyfile(self.path, self.path.with_suffix(".json.corrupt"))
            self._data = {}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"principles": self._data}
        self.path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def level(self, key: str) -> int:
        return int(self._data.get(key, {}).get("level", 1))

    def set_level(self, key: str, level: int) -> None:
        level = max(1, min(MAX_LEVEL, level))
        self._data.setdefault(key, {})["level"] = level
        self._save()

    def record_session(
        self, key: str, promoted: bool, time_per_char: float, accuracy: float
    ) -> None:
        entry = self._data.setdefault(key, {})
        entry["sessions"] = int(entry.get("sessions", 0)) + 1
        best = entry.get("best_time_per_char")
        if best is None or time_per_char < float(best):
            entry["best_time_per_char"] = round(time_per_char, 2)
        if promoted:
            entry["level"] = min(MAX_LEVEL, self.level(key) + 1)
        self._save()

    def record_letters(
        self, key: str, letters: str, correct: bool, day: str | None = None
    ) -> None:
        """Count one attempt (and possibly one error) for each given letter.

        Counts go both into the lifetime totals and into the bucket of
        ``day`` (ISO date, defaults to today).
        """
        entry = self._data.setdefault(key, {})
        buckets: dict[str, dict[str, list[int]]] = entry.setdefault(
            "letters_daily", {}
        )
        day = day or date.today().isoformat()
        for stats in (entry.setdefault("letters", {}), buckets.setdefault(day, {})):
            for letter in set(letters) - {" "}:
                attempts, errors = stats.get(letter, [0, 0])
                stats[letter] = [attempts + 1, errors + (0 if correct else 1)]
        for old_day in sorted(buckets)[:-MAX_DAY_BUCKETS]:
            del buckets[old_day]
        self._save()

    def sessions(self, key: str) -> int:
        return int(self._data.get(key, {}).get("sessions", 0))

    def best_time_per_char(self, key: str) -> float | None:
        best = self._data.get(key, {}).get("best_time_per_char")
        return None if best is None else float(best)

    def letter_stats(self, key: str) -> dict[str, tuple[int, int]]:
        """Per-letter ``(attempts, errors)`` counts."""
        stats = self._data.get(key, {}).get("letters", {})
        return {
            letter: (int(attempts), int(errors))
            for letter, (attempts, errors) in stats.items()
        }

    def letter_recent_rates(self, key: str) -> dict[str, float]:
        """Current per-letter error rate: a weighted average over the
        last ``RECENT_DAYS`` training days.

        Each day contributes its attempt counts scaled by
        ``RECENCY_DECAY ** age`` (age = position among the recent days,
        newest first), so days with many tries count more and recent
        days count most.
        """
        buckets = self._data.get(key, {}).get("letters_daily", {})
        days = sorted(buckets)[-RECENT_DAYS:][::-1]  # ISO dates sort as strings
        weighted: dict[str, list[float]] = {}
        for age, day in enumerate(days):
            day_weight = RECENCY_DECAY**age
            for letter, (attempts, errors) in buckets[day].items():
                acc = weighted.setdefault(letter, [0.0, 0.0])
                acc[0] += day_weight * attempts
                acc[1] += day_weight * errors
        return {
            letter: errors / attempts
            for letter, (attempts, errors) in weighted.items()
            if attempts
        }

    def letter_weights(self, key: str) -> dict[str, float]:
        """Task-generation weights: letters with a bad current score
        weigh more.

        Falls back to lifetime totals for progress files from versions
        without day buckets.
        """
        rates = self.letter_recent_rates(key)
        if not rates:
            stats = self._data.get(key, {}).get("letters", {})
            rates = {
                letter: errors / attempts
                for letter, (attempts, errors) in stats.items()
                if attempts
            }
        return {
            letter: 1.0 + WEAK_LETTER_BOOST * rate
            for letter, rate in rates.items()
        }

    def reset(self, key: str) -> None:
        self._data.pop(key, None)
        self._save()

    def overall_percent(self, keys: list[str]) -> float:
        """Mean progress over the given entries, in 0-100."""
        if not keys:
            return 0.0
        total = sum((self.level(key) - 1) / (MAX_LEVEL - 1) for key in keys)
        return 100.0 * total / len(keys)
