"""Registry of cipher principles, in the order shown in the overview."""

from sifry.principles.base import Principle
from sifry.principles.binary import Binary
from sifry.principles.braille import Braille
from sifry.principles.flags import Flags
from sifry.principles.keyboard import Keyboard
from sifry.principles.morse import Morse
from sifry.principles.numbers import Numbers
from sifry.principles.polish_cross import PolishCross
from sifry.principles.polybius import Polybius
from sifry.principles.semaphore import Semaphore
from sifry.principles.ternary import Ternary

PRINCIPLES: dict[str, Principle] = {
    p.id: p
    for p in (
        Morse(),
        Braille(),
        Semaphore(),
        Flags(),
        Numbers(),
        Binary(),
        Ternary(),
        Polybius(),
        PolishCross(),
        Keyboard(),
    )
}

__all__ = ["PRINCIPLES", "Principle"]
