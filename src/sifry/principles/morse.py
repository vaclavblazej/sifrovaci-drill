"""Morseovka — Morse code."""

from sifry.principles.base import Principle

MORSE_TABLE = {
    "a": ".-", "b": "-...", "c": "-.-.", "d": "-..", "e": ".",
    "f": "..-.", "g": "--.", "h": "....", "i": "..", "j": ".---",
    "k": "-.-", "l": ".-..", "m": "--", "n": "-.", "o": "---",
    "p": ".--.", "q": "--.-", "r": ".-.", "s": "...", "t": "-",
    "u": "..-", "v": "...-", "w": ".--", "x": "-..-", "y": "-.--",
    "z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}

# Letters ordered by code simplicity (length, then dots before dashes),
# so early levels drill the easiest codes first.
LETTER_ORDER = "etianmsurwdkgohvfljpbxcyzq"


class Morse(Principle):
    id = "morse"
    name = "Morseovka"
    implemented = True
    letter_order = LETTER_ORDER

    def encode(self, text: str) -> str:
        """Letters separated by ``/``, words by ``//``.

        >>> Morse().encode("ahoj")
        '.- / .... / --- / .---'
        """
        words = []
        for word in text.split():
            words.append(" / ".join(MORSE_TABLE[c] for c in word))
        return " // ".join(words)
