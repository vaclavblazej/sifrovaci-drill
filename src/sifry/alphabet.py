"""Alphabet handling: normalization of Czech text to plain A-Z.

All cipher principles operate on the 26-letter ASCII alphabet. Czech
diacritics are stripped (á→a, č→c, ...), CH is treated as C+H, and the
5×5 square alphabet drops Q (the common Czech convention).
"""

import unicodedata

ALPHABET26 = "abcdefghijklmnopqrstuvwxyz"
SQUARE25 = "abcdefghijklmnoprstuvwxyz"  # without Q

# Approximate Czech letter frequency after normalization to ASCII.
# Used as the default order in which levels introduce new letters.
FREQUENCY_ORDER = "oeanitvslkrdpmuzjchybgfwxq"


def normalize(text: str) -> str:
    """Lowercase, strip diacritics, and keep only a-z and single spaces.

    >>> normalize("Žluťoučký kůň")
    'zlutoucky kun'
    """
    decomposed = unicodedata.normalize("NFD", text.lower())
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    cleaned = "".join(c if c in ALPHABET26 else " " for c in stripped)
    return " ".join(cleaned.split())
