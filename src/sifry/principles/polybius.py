"""Čtverec 25 písmen (Polybius) — 5×5 square without Q; a letter is the
pair of its row and column digits (a=11, e=15, z=55)."""

from sifry.alphabet import SQUARE25
from sifry.principles.base import Principle


class Polybius(Principle):
    id = "polybius"
    name = "Čtverec 25 písmen"
    implemented = True
    letter_order = SQUARE25  # Q is not in this cipher

    def encode(self, text: str) -> str:
        """>>> Polybius().encode("ahoj")
        '11 23 35 25'
        """
        words = []
        for word in text.split():
            pairs = []
            for c in word:
                index = SQUARE25.index(c)
                pairs.append(f"{index // 5 + 1}{index % 5 + 1}")
            words.append(" ".join(pairs))
        return " / ".join(words)
