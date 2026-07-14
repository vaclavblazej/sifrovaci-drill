"""Binární čísla — letters as 5-bit binary numbers (a=1 ... z=26)."""

from sifry.alphabet import ALPHABET26
from sifry.principles.base import Principle


class Binary(Principle):
    id = "binary"
    name = "Binární čísla"
    implemented = True
    letter_order = ALPHABET26  # numeric order is the natural learning order

    def encode(self, text: str) -> str:
        """>>> Binary().encode("ahoj")
        '00001 01000 01111 01010'
        """
        words = []
        for word in text.split():
            words.append(
                " ".join(format(ALPHABET26.index(c) + 1, "05b") for c in word)
            )
        return " / ".join(words)
