"""Polský kříž (velký) — a 3×3 grid with three letters per cell,
alphabetical including CH (27 slots). A letter's symbol is the border
fragment of its cell plus a dot at the left/middle/right position.

The CH slot exists in the table (cell 3, right) so positions match the
real aid, but text is normalized to C+H, so it is never drilled.
``encode`` gives ``cell-position`` (a = "1-1", z = "9-3"); ``render``
draws the cell fragment with box-drawing characters and the dot.
"""

from sifry.alphabet import ALPHABET26
from sifry.principles.base import Principle

CELLS = (
    ("a", "b", "c"), ("d", "e", "f"), ("g", "h", "ch"),
    ("i", "j", "k"), ("l", "m", "n"), ("o", "p", "q"),
    ("r", "s", "t"), ("u", "v", "w"), ("x", "y", "z"),
)

# letter -> (cell index 0-8, dot position 0-2)
LETTER_SLOT = {
    letter: (cell_index, position)
    for cell_index, cell in enumerate(CELLS)
    for position, letter in enumerate(cell)
    if letter != "ch"
}

DOT_FIELD = ("●  ", " ● ", "  ●")


def letter_glyph(letter: str) -> list[str]:
    """The three display rows of one glyph, e.g. a = ['    │', ' ●  │', '────┘']."""
    cell_index, position = LETTER_SLOT[letter]
    grid_row, grid_col = divmod(cell_index, 3)
    top, bottom = grid_row > 0, grid_row < 2
    left, right = grid_col > 0, grid_col < 2
    left_wall = "│" if left else " "
    right_wall = "│" if right else " "
    rows = [
        ("┌" if left else "─") + "───" + ("┐" if right else "─")
        if top else left_wall + "   " + right_wall,
        left_wall + DOT_FIELD[position] + right_wall,
        ("└" if left else "─") + "───" + ("┘" if right else "─")
        if bottom else left_wall + "   " + right_wall,
    ]
    return rows


class PolishCross(Principle):
    id = "polish_cross"
    name = "Polský kříž"
    implemented = True
    letter_order = ALPHABET26  # the aid is memorized alphabetically

    def encode(self, text: str) -> str:
        """Cell and dot position per letter (both 1-based).

        >>> PolishCross().encode("ahoj")
        '1-1 3-2 6-1 4-2'
        """
        words = []
        for word in text.split():
            words.append(
                " ".join(
                    f"{cell + 1}-{position + 1}"
                    for cell, position in (LETTER_SLOT[c] for c in word)
                )
            )
        return " / ".join(words)

    def render(self, text: str) -> str:
        """Grid-fragment drawings; letters two spaces apart, words further apart."""
        glyphs = []
        for word_index, word in enumerate(text.split()):
            if word_index:
                glyphs.append(["   "] * 3)  # word gap
            glyphs.extend(letter_glyph(c) for c in word)
        if not glyphs:
            return ""
        return "\n".join("  ".join(g[row] for g in glyphs) for row in range(3))
