"""Braillovo písmo — 2×3 dot cells.

``encode`` gives the dot numbers of each letter (a=1, b=12, ...);
``render`` draws the cells as a dot grid, which is what the training
screen shows. Dots are numbered 1-2-3 down the left column and 4-5-6
down the right column.
"""

from sifry.principles.base import Principle

BRAILLE_DOTS = {
    "a": "1", "b": "12", "c": "14", "d": "145", "e": "15",
    "f": "124", "g": "1245", "h": "125", "i": "24", "j": "245",
    "k": "13", "l": "123", "m": "134", "n": "1345", "o": "135",
    "p": "1234", "q": "12345", "r": "1235", "s": "234", "t": "2345",
    "u": "136", "v": "1236", "w": "2456", "x": "1346", "y": "13456",
    "z": "1356",
}

# Cell rows top to bottom: dots (1,4), (2,5), (3,6).
CELL_ROWS = (("1", "4"), ("2", "5"), ("3", "6"))
FILLED, EMPTY = "●", "·"

# Introduce letters with few dots first.
LETTER_ORDER = "".join(
    sorted(BRAILLE_DOTS, key=lambda c: (len(BRAILLE_DOTS[c]), BRAILLE_DOTS[c]))
)


def letter_cell(letter: str) -> list[str]:
    """The three display rows of one braille cell, e.g. ['● ·', '● ·', '· ·']."""
    dots = BRAILLE_DOTS[letter]
    return [
        " ".join(FILLED if dot in dots else EMPTY for dot in row)
        for row in CELL_ROWS
    ]


class Braille(Principle):
    id = "braille"
    name = "Braillovo písmo"
    implemented = True
    letter_order = LETTER_ORDER

    def encode(self, text: str) -> str:
        """Dot numbers per letter.

        >>> Braille().encode("ahoj")
        '1 / 125 / 135 / 245'
        """
        words = []
        for word in text.split():
            words.append(" / ".join(BRAILLE_DOTS[c] for c in word))
        return " // ".join(words)

    def render(self, text: str) -> str:
        """Dot-grid drawing; letters two spaces apart, words further apart."""
        cells = []
        for word_index, word in enumerate(text.split()):
            if word_index:
                cells.append(["   ", "   ", "   "])  # word gap
            cells.extend(letter_cell(c) for c in word)
        if not cells:
            return ""
        return "\n".join("  ".join(cell[row] for cell in cells) for row in range(3))
