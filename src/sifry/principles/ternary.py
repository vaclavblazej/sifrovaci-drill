"""Ternární čísla — letters as 3-digit base-3 numbers (a=1 ... z=26)."""

from sifry.alphabet import ALPHABET26
from sifry.principles.base import Principle


def to_ternary(n: int) -> str:
    digits = ""
    while n:
        digits = str(n % 3) + digits
        n //= 3
    return digits.rjust(3, "0")


class Ternary(Principle):
    id = "ternary"
    name = "Ternární čísla"
    implemented = True
    letter_order = ALPHABET26

    def encode(self, text: str) -> str:
        """>>> Ternary().encode("ahoj")
        '001 022 120 101'
        """
        words = []
        for word in text.split():
            words.append(" ".join(to_ternary(ALPHABET26.index(c) + 1) for c in word))
        return " / ".join(words)
