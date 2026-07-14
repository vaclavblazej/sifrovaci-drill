import json
from pathlib import Path

from sifry.levels import MAX_LEVEL
from sifry.progress import ProgressStore, encode_key


def make_store(tmp_path: Path) -> ProgressStore:
    return ProgressStore(tmp_path / "progress.json")


def test_default_level_is_one(tmp_path):
    assert make_store(tmp_path).level("morse") == 1


def test_set_level_persists(tmp_path):
    store = make_store(tmp_path)
    store.set_level("morse", 7)
    assert make_store(tmp_path).level("morse") == 7


def test_set_level_clamps(tmp_path):
    store = make_store(tmp_path)
    store.set_level("morse", 0)
    assert store.level("morse") == 1
    store.set_level("morse", MAX_LEVEL + 5)
    assert store.level("morse") == MAX_LEVEL


def test_promotion_and_reset(tmp_path):
    store = make_store(tmp_path)
    store.record_session("morse", promoted=True, time_per_char=2.0, accuracy=1.0)
    assert store.level("morse") == 2
    store.record_session("morse", promoted=False, time_per_char=9.0, accuracy=0.5)
    assert store.level("morse") == 2  # never demotes
    store.reset("morse")
    assert store.level("morse") == 1


def test_encode_direction_has_separate_progress(tmp_path):
    store = make_store(tmp_path)
    store.set_level("morse", 7)
    assert store.level(encode_key("morse")) == 1
    store.set_level(encode_key("morse"), 3)
    assert store.level("morse") == 7
    assert make_store(tmp_path).level(encode_key("morse")) == 3


def test_letter_stats_weigh_weak_letters(tmp_path):
    store = make_store(tmp_path)
    store.record_letters("morse", "ab", correct=True)
    store.record_letters("morse", "ab", correct=False)
    store.record_letters("morse", "c", correct=True)
    weights = make_store(tmp_path).letter_weights("morse")
    assert weights["a"] == weights["b"] > weights["c"] == 1.0
    assert "d" not in weights  # unseen letters keep the default weight


def test_record_letters_ignores_spaces(tmp_path):
    store = make_store(tmp_path)
    store.record_letters("morse", "a b", correct=False)
    assert " " not in store.letter_weights("morse")


def test_corrupt_file_is_backed_up_not_overwritten(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text("not json")
    store = ProgressStore(path)
    assert store.level("morse") == 1
    backup = tmp_path / "progress.json.corrupt"
    assert backup.read_text() == "not json"
    store.set_level("morse", 5)
    assert backup.read_text() == "not json"  # the backup survives saves
    assert make_store(tmp_path).level("morse") == 5


def test_invalid_structure_counts_as_corrupt(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text('{"principles": [1, 2]}')
    assert ProgressStore(path).level("morse") == 1
    assert (tmp_path / "progress.json.corrupt").exists()


def test_missing_file_is_not_corrupt(tmp_path):
    make_store(tmp_path)
    assert not (tmp_path / "progress.json.corrupt").exists()


def test_session_and_letter_stats_accessors(tmp_path):
    store = make_store(tmp_path)
    assert store.sessions("morse") == 0
    assert store.best_time_per_char("morse") is None
    assert store.letter_stats("morse") == {}
    store.record_session("morse", promoted=True, time_per_char=2.5, accuracy=1.0)
    store.record_letters("morse", "ab", correct=True)
    store.record_letters("morse", "a", correct=False)
    reloaded = make_store(tmp_path)
    assert reloaded.sessions("morse") == 1
    assert reloaded.best_time_per_char("morse") == 2.5
    assert reloaded.letter_stats("morse") == {"a": (2, 1), "b": (1, 0)}


def test_recent_rates_prefer_recent_days(tmp_path):
    store = make_store(tmp_path)
    # "a" was bad long ago but is fine now; "b" the other way around.
    store.record_letters("morse", "a", correct=False, day="2026-07-01")
    store.record_letters("morse", "a", correct=True, day="2026-07-10")
    store.record_letters("morse", "b", correct=True, day="2026-07-01")
    store.record_letters("morse", "b", correct=False, day="2026-07-10")
    rates = make_store(tmp_path).letter_recent_rates("morse")
    assert rates["b"] > 0.5 > rates["a"]
    weights = make_store(tmp_path).letter_weights("morse")
    assert weights["b"] > weights["a"]


def test_recent_rates_weigh_days_by_attempts(tmp_path):
    store = make_store(tmp_path)
    # One bad day with many tries outweighs a good day with a single try.
    for _ in range(10):
        store.record_letters("morse", "a", correct=False, day="2026-07-09")
    store.record_letters("morse", "a", correct=True, day="2026-07-10")
    rates = store.letter_recent_rates("morse")
    assert rates["a"] > 0.5


def test_letter_weights_fall_back_to_totals(tmp_path):
    # Progress files from versions without day buckets still give weights.
    path = tmp_path / "progress.json"
    path.write_text(
        '{"principles": {"morse": {"letters": {"a": [4, 2], "b": [4, 0]}}}}'
    )
    store = ProgressStore(path)
    assert store.letter_recent_rates("morse") == {}
    weights = store.letter_weights("morse")
    assert weights["a"] > weights["b"] == 1.0
    assert store.letter_stats("morse") == {"a": (4, 2), "b": (4, 0)}


def test_old_day_buckets_are_pruned(tmp_path):
    from sifry.progress import MAX_DAY_BUCKETS

    store = make_store(tmp_path)
    for day in range(1, MAX_DAY_BUCKETS + 10):
        store.record_letters("morse", "a", correct=True, day=f"2026-01-{day:03d}")
    entry = json.loads((tmp_path / "progress.json").read_text())
    buckets = entry["principles"]["morse"]["letters_daily"]
    assert len(buckets) == MAX_DAY_BUCKETS
    # Lifetime totals survive the pruning.
    assert store.letter_stats("morse")["a"] == (MAX_DAY_BUCKETS + 9, 0)


def test_overall_percent(tmp_path):
    store = make_store(tmp_path)
    assert store.overall_percent(["morse", "braille"]) == 0.0
    store.set_level("morse", MAX_LEVEL)
    assert store.overall_percent(["morse", "braille"]) == 50.0
    assert store.overall_percent([]) == 0.0
