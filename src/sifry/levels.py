"""Level model shared by all principles.

100 levels per principle, derived purely from the level number; the
principle supplies the order in which letters are introduced.

Letters are introduced gradually: level 1 starts with the first three
letters of ``letter_order`` and each further "nové písmeno" level adds
one more, spread evenly up to ``LAST_INTRO_LEVEL``. The remaining
levels strengthen what was learned. Every level has a kind the user
can see:

- ``NEW``      (nové písmeno) — tasks heavily prefer the new letter,
- ``PRACTICE`` (procvičování) — recently introduced letters preferred,
- ``MIX``      (opakování)    — everything learned so far,
- ``WEAK``     (slabá místa)  — the user's weakest letters preferred.

Tasks are drawn from a corpus of real Czech words (the dictionary is
pre-processed per letter order, see ``words.indexed_words``). Small
early subsets spell only a handful of words, so the corpus is padded
with random letter groups up to ``MIN_CORPUS`` entries — early levels
mix real words with short drills instead of repeating the same few
words. Within a sampled batch of candidates longer words and words with
weak letters win, so word length grows as fast as the learned subset
allows and real words beat the short random groups once available.
Every use of a word within a session lowers its score
(``REPEAT_PENALTY``), so the best-scoring words rotate instead of the
same one winning every sample, and a task never repeats any word of the
immediately preceding task.

Late MIX levels test short sentences instead of single words: from
``SENTENCE_LEVEL`` an opakování task joins two independently drawn
words, from ``SENTENCE_LEVEL_3`` three (``LevelSpec.task_words``).

A session is ``SESSION_TASKS`` tasks; meeting both the accuracy and the
time-per-character requirement promotes one level. Demotion is never
automatic. Weak letters come from a per-letter weight map (see
``ProgressStore.letter_weights``).
"""

import random
from dataclasses import dataclass
from enum import Enum
from functools import cache

from sifry.words import Word, indexed_words

MAX_LEVEL = 100
LAST_INTRO_LEVEL = 75  # the last letter is introduced here at the latest
START_LETTERS = 3  # letters known from level 1
SESSION_TASKS = 10
MIN_ACCURACY = 0.9
WORD_SAMPLE = 8  # word candidates per task; the best-scoring one wins
MIN_RANK_POOL = 20  # below this many rank-limited words use the whole dictionary
MIN_CORPUS = 20  # random letter groups pad the corpus to this many "words"
LENGTH_BONUS = 0.06  # candidate score per letter — nudges toward longer words
RECENT_INTROS = 3  # PRACTICE focuses on letters from this many latest intros
WEAK_FOCUS_COUNT = 4  # letters a WEAK level concentrates on
WEAK_THRESHOLD = 1.05  # minimal weight for a letter to count as weak
FOCUS_GROUP_BOOST = 4.0  # focus-letter weight multiplier in fallback drills
SENTENCE_LEVEL = 40  # MIX levels test two-word sentences from here
SENTENCE_LEVEL_3 = 70  # ... and three-word sentences from here
REPEAT_PENALTY = 0.2  # candidate score malus per prior use in the session


class LevelKind(Enum):
    NEW = "new"
    PRACTICE = "practice"
    MIX = "mix"
    WEAK = "weak"


KIND_NAMES = {
    LevelKind.NEW: "nové písmeno",
    LevelKind.PRACTICE: "procvičování",
    LevelKind.MIX: "opakování",
    LevelKind.WEAK: "slabá místa",
}

# Target fraction of tasks containing a focus letter, per level kind.
FOCUS_SHARE = {
    LevelKind.NEW: 0.8,
    LevelKind.PRACTICE: 0.6,
    LevelKind.MIX: 0.0,
    LevelKind.WEAK: 0.7,
}


@dataclass(frozen=True)
class LevelSpec:
    level: int
    kind: LevelKind
    letter_order: str  # the principle's full introduction order
    letters: str  # learned subset — always a prefix of letter_order
    new_letters: str  # letters first introduced at this level ("" otherwise)
    focus_letters: str  # letters tasks prefer ("" = none, or dynamic for WEAK)
    focus_share: float  # target fraction of tasks containing a focus letter
    seq_len: int  # letters per fallback drill group
    max_time_per_char: float  # seconds; average must be at or below this
    min_accuracy: float
    word_len_max: int  # longest allowed word
    word_rank: int  # preferred pool: this many most frequent words
    task_words: int  # words per task; >1 = sentence, confirmed with Enter


@dataclass(frozen=True)
class Task:
    display: str  # solution as shown in the reveal (may have diacritics)
    answer: str  # normalized expected input


@cache
def intro_schedule(letter_order: str) -> dict[int, str]:
    """Level -> letters newly introduced there.

    Level 1 introduces the first ``START_LETTERS`` letters; each further
    letter gets its own level, spread evenly up to ``LAST_INTRO_LEVEL``.
    """
    schedule = {1: letter_order[:START_LETTERS]}
    extra = len(letter_order) - START_LETTERS
    for i in range(1, extra + 1):
        level = round(1 + (LAST_INTRO_LEVEL - 1) * i / extra)
        while level in schedule:  # only short orders can collide
            level += 1
        schedule[level] = letter_order[START_LETTERS + i - 1]
    return schedule


def level_spec(
    level: int, letter_order: str, min_accuracy: float = MIN_ACCURACY
) -> LevelSpec:
    level = max(1, min(MAX_LEVEL, level))
    schedule = intro_schedule(letter_order)
    new_letters = schedule.get(level, "")
    intros_so_far = sorted(lvl for lvl in schedule if lvl <= level)
    letters = letter_order[: sum(len(schedule[lvl]) for lvl in intros_so_far)]

    if new_letters:
        kind = LevelKind.NEW
        focus = new_letters
    elif level - 1 in schedule:
        kind = LevelKind.PRACTICE
        focus = "".join(schedule[lvl] for lvl in intros_so_far[-RECENT_INTROS:])
    elif level % 3 == 0:
        kind = LevelKind.WEAK
        focus = ""  # resolved from the weight map at task time
    else:
        kind = LevelKind.MIX
        focus = ""

    task_words = 1
    if kind is LevelKind.MIX:
        task_words += (level >= SENTENCE_LEVEL) + (level >= SENTENCE_LEVEL_3)

    progress = (level - 1) / (MAX_LEVEL - 1)
    return LevelSpec(
        level=level,
        kind=kind,
        letter_order=letter_order,
        letters=letters,
        new_letters=new_letters,
        focus_letters=focus,
        focus_share=FOCUS_SHARE[kind],
        seq_len=2 + round(3 * progress),  # 2 -> 5
        max_time_per_char=10.0 - 8.5 * progress,  # 10 s -> 1.5 s per char
        min_accuracy=min_accuracy,
        word_len_max=6 + round(6 * progress),  # 6 -> 12 letters
        word_rank=800 + round(2200 * progress),  # 800 -> 3000 most frequent
        task_words=task_words,
    )


def weak_letters(
    weights: dict[str, float], letters: str, count: int = WEAK_FOCUS_COUNT
) -> str:
    """The weakest known letters — what a WEAK level concentrates on."""
    weak = [c for c in letters if weights.get(c, 1.0) > WEAK_THRESHOLD]
    weak.sort(key=lambda c: -weights[c])
    return "".join(weak[:count])


def _score(word: Word, weights: dict[str, float], uses: int = 0) -> float:
    """Candidate score: weak letters and greater length win the sample;
    every prior use in the session lowers the score so words rotate."""
    mean_weight = sum(weights.get(c, 1.0) for c in word.answer) / len(word.answer)
    return mean_weight + LENGTH_BONUS * len(word.answer) - REPEAT_PENALTY * uses


def _task_focus(spec: LevelSpec, weights: dict[str, float]) -> str:
    if spec.kind is LevelKind.WEAK:
        return weak_letters(weights, spec.letters)
    return spec.focus_letters


def _letter_group(spec: LevelSpec, rng: random.Random, weights: dict[str, float],
                  focus: str) -> str:
    group_weights = [
        weights.get(c, 1.0) * (FOCUS_GROUP_BOOST if c in focus else 1.0)
        for c in spec.letters
    ]
    group = "".join(rng.choices(spec.letters, weights=group_weights, k=spec.seq_len))
    # A new letter's drill must actually contain that letter.
    if spec.new_letters and not set(group) & set(spec.new_letters):
        position = rng.randrange(len(group))
        letter = rng.choice(spec.new_letters)
        group = group[:position] + letter + group[position + 1 :]
    return group


def _pick_word(
    spec: LevelSpec,
    rng: random.Random,
    weights: dict[str, float],
    used: dict[str, int],
    avoid: frozenset[str],
) -> Word:
    known = len(spec.letters)
    available = [
        iw
        for iw in indexed_words(spec.letter_order)
        if iw.need <= known and len(iw.word.answer) <= spec.word_len_max
    ]
    ranked = [iw for iw in available if iw.rank < spec.word_rank]
    # With few learned letters the frequent-word pool is too small; any
    # dictionary word the subset can spell beats a random letter group.
    corpus = [iw.word for iw in (ranked if len(ranked) >= MIN_RANK_POOL else available)]
    focus = _task_focus(spec, weights)
    # A small subset spells only a handful of words; random letter groups
    # top the corpus up to MIN_CORPUS so early tasks stay varied.
    while len(corpus) < MIN_CORPUS:
        group = _letter_group(spec, rng, weights, focus)
        corpus.append(Word(display=group, answer=group))
    if focus:
        focused = [w for w in corpus if set(w.answer) & set(focus)]
        if focused and rng.random() < spec.focus_share:
            corpus = focused
    # Never repeat the previous task (or an earlier word of this
    # sentence) — unless the avoided words are all the corpus has.
    fresh = [w for w in corpus if w.answer not in avoid]
    if fresh:
        corpus = fresh
    sample = [rng.choice(corpus) for _ in range(WORD_SAMPLE)]
    return max(sample, key=lambda w: _score(w, weights, used.get(w.answer, 0)))


def make_task(
    spec: LevelSpec,
    rng: random.Random,
    weights: dict[str, float] | None = None,
    used: dict[str, int] | None = None,
    avoid: frozenset[str] = frozenset(),
) -> Task:
    weights = weights or {}
    used = {} if used is None else used
    words: list[Word] = []
    for _ in range(spec.task_words):
        block = avoid | {w.answer for w in words}
        words.append(_pick_word(spec, rng, weights, used, block))
    return Task(
        display=" ".join(w.display for w in words),
        answer=" ".join(w.answer for w in words),
    )


def make_session(
    spec: LevelSpec,
    rng: random.Random | None = None,
    weights: dict[str, float] | None = None,
    tasks: int = SESSION_TASKS,
) -> list[Task]:
    rng = rng or random.Random()
    used: dict[str, int] = {}
    session: list[Task] = []
    previous: frozenset[str] = frozenset()
    for _ in range(tasks):
        task = make_task(spec, rng, weights, used=used, avoid=previous)
        session.append(task)
        answers = task.answer.split(" ")
        for answer in answers:
            used[answer] = used.get(answer, 0) + 1
        previous = frozenset(answers)
    return session
