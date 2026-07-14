"""Semafor — flag semaphore; each letter is two arms at two of eight
directions, 45° apart, as seen by the receiver.

Positions are numbered 0-7: 0 = down (rest), then counterclockwise from
the viewer's lower left: 1 = down-left, 2 = left, 3 = up-left, 4 = up,
5 = up-right, 6 = right, 7 = down-right. ``encode`` gives the position
pair (a = "0-1"); ``render`` draws each letter as a 3×3 glyph with the
two arms as line characters around a center point.
"""

from sifry.principles.base import Principle

# Unordered position pairs; the standard "semaphore circles" table
# (the pairs {3,7} and {4,5} are the annul and numeral signals).
SEMAPHORE_ARMS = {
    "a": (0, 1), "b": (0, 2), "c": (0, 3), "d": (0, 4), "e": (0, 5),
    "f": (0, 6), "g": (0, 7),
    "h": (1, 2), "i": (1, 3), "k": (1, 4), "l": (1, 5), "m": (1, 6),
    "n": (1, 7),
    "o": (2, 3), "p": (2, 4), "q": (2, 5), "r": (2, 6), "s": (2, 7),
    "t": (3, 4), "u": (3, 5), "y": (3, 6),
    "j": (4, 6), "v": (4, 7),
    "w": (5, 6), "x": (5, 7),
    "z": (6, 7),
}

# Position -> (row, column, character) in the 3×3 glyph; center is (1, 1).
ARM_GLYPH = {
    0: (2, 1, "|"),
    1: (2, 0, "/"),
    2: (1, 0, "─"),
    3: (0, 0, "\\"),
    4: (0, 1, "|"),
    5: (0, 2, "/"),
    6: (1, 2, "─"),
    7: (2, 2, "\\"),
}
CENTER = "o"

# The circles in order (one arm down first), easiest signals first.
LETTER_ORDER = "abcdefg" + "hiklmn" + "opqrs" + "tuy" + "jv" + "wx" + "z"


def letter_glyph(letter: str) -> list[str]:
    """The three display rows of one semaphore glyph, e.g. a = ['   ', ' o ', '/| ']."""
    grid = [[" "] * 3 for _ in range(3)]
    grid[1][1] = CENTER
    for position in SEMAPHORE_ARMS[letter]:
        row, col, char = ARM_GLYPH[position]
        grid[row][col] = char
    return ["".join(row) for row in grid]


class Semaphore(Principle):
    id = "semaphore"
    name = "Semafor"
    implemented = True
    letter_order = LETTER_ORDER

    def encode(self, text: str) -> str:
        """Arm position pairs per letter.

        >>> Semaphore().encode("ahoj")
        '0-1 1-2 2-3 4-6'
        """
        words = []
        for word in text.split():
            words.append(" ".join("{}-{}".format(*SEMAPHORE_ARMS[c]) for c in word))
        return " / ".join(words)

    def render(self, text: str) -> str:
        """Arm-angle drawings; letters two spaces apart, words further apart."""
        glyphs = []
        for word_index, word in enumerate(text.split()):
            if word_index:
                glyphs.append(["   ", "   ", "   "])  # word gap
            glyphs.extend(letter_glyph(c) for c in word)
        if not glyphs:
            return ""
        return "\n".join("  ".join(g[row] for g in glyphs) for row in range(3))
