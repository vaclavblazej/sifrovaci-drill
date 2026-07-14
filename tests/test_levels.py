import random

from sifry.alphabet import ALPHABET26, FREQUENCY_ORDER
from sifry.levels import (
    LAST_INTRO_LEVEL,
    MAX_LEVEL,
    SENTENCE_LEVEL,
    SENTENCE_LEVEL_3,
    SESSION_TASKS,
    LevelKind,
    intro_schedule,
    level_spec,
    make_session,
    weak_letters,
)
from sifry.words import load_words


def test_first_level_introduces_first_letters():
    spec = level_spec(1, FREQUENCY_ORDER)
    assert spec.kind is LevelKind.NEW
    assert spec.new_letters == FREQUENCY_ORDER[:3]
    assert spec.letters == FREQUENCY_ORDER[:3]


def test_every_letter_gets_an_intro_level():
    schedule = intro_schedule(FREQUENCY_ORDER)
    introduced = "".join(schedule[level] for level in sorted(schedule))
    assert introduced == FREQUENCY_ORDER
    assert max(schedule) <= LAST_INTRO_LEVEL


def test_letters_grow_and_time_shrinks():
    specs = [level_spec(lvl, FREQUENCY_ORDER) for lvl in range(1, MAX_LEVEL + 1)]
    for prev, cur in zip(specs, specs[1:]):
        assert len(cur.letters) >= len(prev.letters)
        assert cur.max_time_per_char < prev.max_time_per_char
        assert cur.word_len_max >= prev.word_len_max
    assert set(level_spec(LAST_INTRO_LEVEL, FREQUENCY_ORDER).letters) == set(
        ALPHABET26
    )


def test_all_level_kinds_occur():
    kinds = {level_spec(lvl, FREQUENCY_ORDER).kind for lvl in range(1, MAX_LEVEL + 1)}
    assert kinds == set(LevelKind)


def test_intro_is_followed_by_practice():
    schedule = intro_schedule(FREQUENCY_ORDER)
    for level in sorted(schedule):
        if level + 1 <= MAX_LEVEL and level + 1 not in schedule:
            assert level_spec(level + 1, FREQUENCY_ORDER).kind is LevelKind.PRACTICE


def test_session_respects_learned_letters():
    spec = level_spec(5, FREQUENCY_ORDER)
    tasks = make_session(spec, random.Random(42))
    assert len(tasks) == SESSION_TASKS
    for task in tasks:
        assert set(task.answer) <= set(spec.letters)


def test_small_pools_are_padded_with_letter_groups():
    # Level 5 spells only a few real words; random letter groups pad the
    # corpus so the session mixes words with short drills instead of
    # cycling the same handful.
    spec = level_spec(5, FREQUENCY_ORDER)
    dictionary = {w.answer for w in load_words()}
    tasks = make_session(spec, random.Random(3), tasks=30)
    answers = {t.answer for t in tasks}
    assert any(a in dictionary for a in answers)
    assert any(a not in dictionary for a in answers)
    assert all(set(a) <= set(spec.letters) for a in answers)


def test_words_appear_early():
    # With only a handful of learned letters real words already dominate.
    spec = level_spec(12, FREQUENCY_ORDER)
    dictionary = {w.answer for w in load_words()}
    tasks = make_session(spec, random.Random(1), tasks=20)
    real = sum(task.answer in dictionary for task in tasks)
    assert real >= 15


def test_new_letter_level_focuses_on_it():
    schedule = intro_schedule(FREQUENCY_ORDER)
    level = sorted(schedule)[8]  # a mid intro level with words available
    spec = level_spec(level, FREQUENCY_ORDER)
    assert spec.kind is LevelKind.NEW
    tasks = make_session(spec, random.Random(42), tasks=30)
    containing = sum(bool(set(t.answer) & set(spec.new_letters)) for t in tasks)
    assert containing >= 18  # heavily preferred (~80 % target)


def test_practice_level_prefers_recent_letters():
    schedule = intro_schedule(FREQUENCY_ORDER)
    level = sorted(schedule)[10] + 1
    spec = level_spec(level, FREQUENCY_ORDER)
    assert spec.kind is LevelKind.PRACTICE
    assert spec.focus_letters
    assert set(spec.focus_letters) <= set(spec.letters)
    tasks = make_session(spec, random.Random(42), tasks=30)
    containing = sum(bool(set(t.answer) & set(spec.focus_letters)) for t in tasks)
    assert containing >= 15


def test_weak_level_targets_weak_letters():
    weak_level = next(
        lvl
        for lvl in range(1, MAX_LEVEL + 1)
        if level_spec(lvl, FREQUENCY_ORDER).kind is LevelKind.WEAK
        and len(level_spec(lvl, FREQUENCY_ORDER).letters) > 10
    )
    spec = level_spec(weak_level, FREQUENCY_ORDER)
    weak = spec.letters[-1]  # the least frequent learned letter
    weights = {c: 1.0 for c in spec.letters} | {weak: 4.0}
    assert weak_letters(weights, spec.letters) == weak
    tasks = make_session(spec, random.Random(42), weights=weights, tasks=30)
    with_weak = sum(weak in task.answer for task in tasks)
    baseline = sum(
        weak in task.answer
        for task in make_session(spec, random.Random(42), tasks=30)
    )
    assert with_weak > baseline


def test_weights_bias_word_choice():
    mix_level = next(
        lvl
        for lvl in range(40, MAX_LEVEL + 1)
        if level_spec(lvl, FREQUENCY_ORDER).kind is LevelKind.MIX
        and "z" in level_spec(lvl, FREQUENCY_ORDER).letters
    )
    spec = level_spec(mix_level, FREQUENCY_ORDER)
    weights = {c: 1.0 for c in FREQUENCY_ORDER} | {"z": 50.0}
    tasks = make_session(spec, random.Random(42), weights=weights, tasks=30)
    with_z = sum("z" in task.answer for task in tasks)
    baseline = sum(
        "z" in task.answer
        for task in make_session(spec, random.Random(42), tasks=30)
    )
    assert with_z > baseline


def test_longer_words_come_with_higher_levels():
    def mean_len(level: int) -> float:
        tasks = make_session(level_spec(level, FREQUENCY_ORDER), random.Random(7), tasks=30)
        return sum(len(t.answer) for t in tasks) / len(tasks)

    assert mean_len(90) > mean_len(10)
    late = level_spec(MAX_LEVEL, FREQUENCY_ORDER)
    assert late.word_len_max == 12
    assert late.word_rank == 3000


def test_word_length_respects_cap():
    spec = level_spec(20, FREQUENCY_ORDER)
    tasks = make_session(spec, random.Random(42), tasks=30)
    assert all(len(task.answer) <= spec.word_len_max for task in tasks)


def test_sentences_only_on_late_mix_levels():
    for level in range(1, MAX_LEVEL + 1):
        spec = level_spec(level, FREQUENCY_ORDER)
        if spec.kind is not LevelKind.MIX:
            assert spec.task_words == 1, level
        elif level >= SENTENCE_LEVEL_3:
            assert spec.task_words == 3, level
        elif level >= SENTENCE_LEVEL:
            assert spec.task_words == 2, level
        else:
            assert spec.task_words == 1, level


def test_sentence_tasks_join_independent_words():
    mix_level = next(
        lvl
        for lvl in range(SENTENCE_LEVEL, MAX_LEVEL + 1)
        if level_spec(lvl, FREQUENCY_ORDER).kind is LevelKind.MIX
    )
    spec = level_spec(mix_level, FREQUENCY_ORDER)
    assert spec.task_words == 2
    for task in make_session(spec, random.Random(42)):
        assert len(task.answer.split(" ")) == spec.task_words
        assert len(task.display.split(" ")) == spec.task_words
        assert all(
            len(word) <= spec.word_len_max for word in task.answer.split(" ")
        )
        assert set(task.answer) <= set(spec.letters) | {" "}


def test_no_back_to_back_repeats():
    for level in (1, 5, 12, 30, 50):
        spec = level_spec(level, FREQUENCY_ORDER)
        for seed in range(5):
            tasks = make_session(spec, random.Random(seed), tasks=30)
            answers = [t.answer for t in tasks]
            assert all(a != b for a, b in zip(answers, answers[1:])), level


def test_sessions_rotate_words_instead_of_repeating():
    # The best-scoring word must not win every sample: each use lowers
    # a word's score (REPEAT_PENALTY), so sessions stay varied even on
    # the small early corpora.
    spec = level_spec(12, FREQUENCY_ORDER)
    tasks = make_session(spec, random.Random(42), tasks=20)
    assert len({t.answer for t in tasks}) >= 12


def test_sentences_never_repeat_a_word_within_the_task():
    mix_level = next(
        lvl
        for lvl in range(SENTENCE_LEVEL, MAX_LEVEL + 1)
        if level_spec(lvl, FREQUENCY_ORDER).kind is LevelKind.MIX
    )
    spec = level_spec(mix_level, FREQUENCY_ORDER)
    for seed in range(5):
        for task in make_session(spec, random.Random(seed)):
            words = task.answer.split(" ")
            assert len(set(words)) == len(words)


def test_session_length_is_configurable():
    spec = level_spec(5, FREQUENCY_ORDER)
    assert len(make_session(spec, random.Random(1), tasks=5)) == 5
