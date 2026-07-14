"""Klávesnice — letters by their position on the Czech QWERTZ keyboard,
written as row-column (q=1-1, a=2-1, m=3-7)."""

from sifry.principles.base import Principle

ROWS = ("qwertzuiop", "asdfghjkl", "yxcvbnm")

KEY_POSITION = {
    letter: (row_index + 1, col_index + 1)
    for row_index, row in enumerate(ROWS)
    for col_index, letter in enumerate(row)
}


class Keyboard(Principle):
    id = "keyboard"
    name = "Klávesnice"
    implemented = True
    letter_order = "".join(ROWS)  # learn the keyboard row by row

    def encode(self, text: str) -> str:
        """>>> Keyboard().encode("ahoj")
        '2-1 2-6 1-9 2-7'
        """
        words = []
        for word in text.split():
            words.append(
                " ".join("{}-{}".format(*KEY_POSITION[c]) for c in word)
            )
        return " / ".join(words)
