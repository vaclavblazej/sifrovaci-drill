"""Vlajková abeceda — international maritime signal flags.

``render`` draws each flag as a 5×8 grid of colored background cells
(rich ``Text``); the patterns approximate the real designs, including
the swallowtails of A and B. ``encode`` gives a short Czech description
of each flag, used as the text fallback.
"""

from rich.text import Text

from sifry.principles.base import Principle

# Pattern cells: r=červená, w=bílá, b=modrá, y=žlutá, k=černá, .=nic
CELL_STYLE = {
    "r": "on red",
    "w": "on white",
    "b": "on blue",
    "y": "on yellow",
    "k": "on grey30",  # black would vanish on dark terminals
    ".": "",
}

FLAG_ROWS, FLAG_COLS = 5, 8

FLAG_PATTERNS = {
    "a": ("wwwwbbbb", "wwwwbbb.", "wwwwbb..", "wwwwbbb.", "wwwwbbbb"),
    "b": ("rrrrrrrr", "rrrrrrr.", "rrrrrr..", "rrrrrrr.", "rrrrrrrr"),
    "c": ("bbbbbbbb", "wwwwwwww", "rrrrrrrr", "wwwwwwww", "bbbbbbbb"),
    "d": ("yyyyyyyy", "bbbbbbbb", "bbbbbbbb", "bbbbbbbb", "yyyyyyyy"),
    "e": ("bbbbbbbb", "bbbbbbbb", "bbbbbbbb", "rrrrrrrr", "rrrrrrrr"),
    "f": ("wwwrrwww", "wwrrrrww", "rrrrrrrr", "wwrrrrww", "wwwrrwww"),
    "g": ("ybybybyb",) * 5,
    "h": ("wwwwrrrr",) * 5,
    "i": ("yyyyyyyy", "yyykkyyy", "yykkkkyy", "yyykkyyy", "yyyyyyyy"),
    "j": ("bbbbbbbb", "bbbbbbbb", "wwwwwwww", "bbbbbbbb", "bbbbbbbb"),
    "k": ("yyyybbbb",) * 5,
    "l": ("yyyykkkk", "yyyykkkk", "yyyykkkk", "kkkkyyyy", "kkkkyyyy"),
    "m": ("wbbbbbbw", "bbwbbwbb", "bbbwwbbb", "bbwbbwbb", "wbbbbbbw"),
    "n": ("bbwwbbww", "wwbbwwbb", "bbwwbbww", "wwbbwwbb", "bbwwbbww"),
    "o": ("yrrrrrrr", "yyrrrrrr", "yyyyrrrr", "yyyyyyrr", "yyyyyyyr"),
    "p": ("bbbbbbbb", "bbwwwwbb", "bbwwwwbb", "bbwwwwbb", "bbbbbbbb"),
    "q": ("yyyyyyyy",) * 5,
    "r": ("rrryyrrr", "rrryyrrr", "yyyyyyyy", "rrryyrrr", "rrryyrrr"),
    "s": ("wwwwwwww", "wwbbbbww", "wwbbbbww", "wwbbbbww", "wwwwwwww"),
    "t": ("rrrwwbbb",) * 5,
    "u": ("rrrrwwww", "rrrrwwww", "rrrrwwww", "wwwwrrrr", "wwwwrrrr"),
    "v": ("rwwwwwwr", "wwrwwrww", "wwwrrwww", "wwrwwrww", "rwwwwwwr"),
    "w": ("bbbbbbbb", "bwwwwwwb", "bwrrrrwb", "bwwwwwwb", "bbbbbbbb"),
    "x": ("wwwbbwww", "wwwbbwww", "bbbbbbbb", "wwwbbwww", "wwwbbwww"),
    "y": ("yybbyybb", "ybbyybby", "bbyybbyy", "byybbyyb", "yybbyybb"),
    "z": ("kyyyyyyb", "kkyyyybb", "kkkkbbbb", "kkrrrrbb", "krrrrrrb"),
}

FLAG_DESCRIPTIONS = {
    "a": "svisle bílá+modrá, vlaštovčí ocas",
    "b": "červená, vlaštovčí ocas",
    "c": "pruhy modrá-bílá-červená-bílá-modrá",
    "d": "pruhy žlutá-modrá-žlutá",
    "e": "modrá nad červenou",
    "f": "bílá s červeným kosočtvercem",
    "g": "svislé pruhy žluté a modré",
    "h": "svisle bílá+červená",
    "i": "žlutá s černým kruhem",
    "j": "pruhy modrá-bílá-modrá",
    "k": "svisle žlutá+modrá",
    "l": "čtvrcená žlutá a černá",
    "m": "modrá s bílým ondřejským křížem",
    "n": "modrobílá šachovnice",
    "o": "úhlopříčně červená nad žlutou",
    "p": "modrá s bílým obdélníkem",
    "q": "celá žlutá",
    "r": "červená se žlutým křížem",
    "s": "bílá s modrým obdélníkem",
    "t": "svislé pruhy červená-bílá-modrá",
    "u": "čtvrcená červená a bílá",
    "v": "bílá s červeným ondřejským křížem",
    "w": "modrá, bílá, uvnitř červená",
    "x": "bílá s modrým křížem",
    "y": "šikmé pruhy žluté a červené",
    "z": "úhlopříčně čtvrcená žlutá-černá-červená-modrá",
}

# Simple designs first: solid colors, halves, quarters, then stripes,
# central shapes, crosses and the busiest patterns last.
LETTER_ORDER = "qbehak" + "oult" + "jdgc" + "fpsi" + "rxmv" + "wnyz"


class Flags(Principle):
    id = "flags"
    name = "Vlajková abeceda"
    implemented = True
    encodable = False  # the text form is a prose description
    letter_order = LETTER_ORDER

    def encode(self, text: str) -> str:
        """Czech color descriptions per letter.

        >>> Flags().encode("ab")
        'svisle bílá+modrá, vlaštovčí ocas / červená, vlaštovčí ocas'
        """
        words = []
        for word in text.split():
            words.append(" / ".join(FLAG_DESCRIPTIONS[c] for c in word))
        return " // ".join(words)

    def render(self, text: str) -> Text:
        """Colored flag drawings; letters two cells apart, words further apart."""
        patterns = []
        for word_index, word in enumerate(text.split()):
            if word_index:
                patterns.append(("." * 4,) * FLAG_ROWS)  # word gap
            patterns.extend(FLAG_PATTERNS[c] for c in word)
        result = Text()
        for row in range(FLAG_ROWS):
            if row:
                result.append("\n")
            for index, pattern in enumerate(patterns):
                if index:
                    result.append("  ")
                for cell in pattern[row]:
                    result.append(" ", style=CELL_STYLE[cell])
        return result
