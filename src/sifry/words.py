"""Czech word list backbone.

Words live in ``data/words_cs.txt`` (one lowercase word per line, with
diacritics). Each word keeps its display form for the solution reveal and
a normalized A-Z form used for encoding and answer checking.

``indexed_words`` pre-processes the dictionary for one letter order
(cached, warmed at app startup): every spellable word gets its frequency
rank and the number of letters of the order that must be learned before
the word can appear in a task.
"""

from dataclasses import dataclass
from functools import cache
from importlib.resources import files

from sifry.alphabet import normalize


@dataclass(frozen=True)
class Word:
    display: str  # original form with diacritics, e.g. "kůň"
    answer: str  # normalized form, e.g. "kun"


@cache
def load_words() -> tuple[Word, ...]:
    """Load and normalize the bundled word list."""
    raw = files("sifry.data").joinpath("words_cs.txt").read_text(encoding="utf-8")
    words = []
    for line in raw.splitlines():
        display = line.strip()
        if display and not display.startswith("#"):
            words.append(Word(display=display, answer=normalize(display)))
    return tuple(words)


def words_from_letters(words: tuple[Word, ...], allowed: str) -> tuple[Word, ...]:
    """Words whose normalized form uses only the ``allowed`` letters."""
    allowed_set = set(allowed)
    return tuple(w for w in words if w.answer and set(w.answer) <= allowed_set)


@dataclass(frozen=True)
class IndexedWord:
    word: Word
    rank: int  # frequency rank: position in the word list (0 = most frequent)
    need: int  # letters of the order that must be known: max position + 1


@cache
def indexed_words(letter_order: str) -> tuple[IndexedWord, ...]:
    """Pre-process the dictionary for one letter order.

    Words that cannot be spelled with the order at all (e.g. words with
    Q for the 25-letter square) are dropped; the rest keep the frequency
    order of the source list.
    """
    positions = {letter: i for i, letter in enumerate(letter_order)}
    indexed = []
    for rank, word in enumerate(load_words()):
        letters = set(word.answer)
        if letters <= positions.keys():
            need = 1 + max(positions[letter] for letter in letters)
            indexed.append(IndexedWord(word=word, rank=rank, need=need))
    return tuple(indexed)
