"""Číselná abeceda — letters as their alphabet position (a=1 ... z=26)."""

from sifry.alphabet import ALPHABET26
from sifry.principles.base import Principle


class Numbers(Principle):
    id = "numbers"
    name = "Číselná abeceda"
    implemented = True
    letter_order = ALPHABET26

    def encode(self, text: str) -> str:
        """>>> Numbers().encode("ahoj")
        '1 8 15 10'
        """
        words = []
        for word in text.split():
            words.append(" ".join(str(ALPHABET26.index(c) + 1) for c in word))
        return " / ".join(words)
