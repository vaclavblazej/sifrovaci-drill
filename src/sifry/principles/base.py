"""Base class for cipher principles.

A principle knows how to encode normalized A-Z text and how to render
the encoded task in the terminal. ``render`` returns a Rich renderable;
the default is the plain encoded string, which suits text principles
like Morse. Visual principles (semafor, braille, vlajková abeceda)
override it with Unicode/ASCII art later.
"""

from rich.console import RenderableType

from sifry.alphabet import FREQUENCY_ORDER


def _edit_distance(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        current = [i]
        for j, cb in enumerate(b, start=1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (ca != cb),
                )
            )
        previous = current
    return previous[-1]


class Principle:
    id: str = ""
    name: str = ""  # Czech display name
    implemented: bool = False
    # Whether the šifrování direction can be trained: the user must be
    # able to type the ``encode`` form (flags describe colors in prose,
    # so they opt out).
    encodable: bool = True
    # Order in which levels introduce letters; principles with a natural
    # simplicity order (e.g. Morse code length) override this.
    letter_order: str = FREQUENCY_ORDER

    def encode(self, text: str) -> str:
        """Encode normalized a-z text (with spaces) into the cipher."""
        raise NotImplementedError(f"{self.name}: zatím neimplementováno")

    def render(self, text: str) -> RenderableType:
        """Renderable shown as the task; defaults to the encoded string."""
        return self.encode(text)

    def confusable_with(self, letter: str, among: str, count: int = 2) -> str:
        """Letters from ``among`` easiest to confuse with ``letter``.

        Generic heuristic on the ``encode`` forms: small edit distance,
        with a mirrored code (the reversal of the other) counting as
        very close — that covers the classic Morse/semaphore swaps.
        Shown on the intro card of a "nové písmeno" level.
        """
        target = self.encode(letter)

        def distance(other: str) -> float:
            code = self.encode(other)
            return min(
                float(_edit_distance(target, code)),
                0.5 + _edit_distance(target, code[::-1]),
            )

        ranked = sorted((c for c in among if c != letter), key=distance)
        return "".join(ranked[:count])

    def normalize_encoded(self, text: str) -> str:
        """Canonical form for comparing a typed encoding.

        Lenient about spacing: separators get single spaces around them,
        so ``".-/...."`` matches ``".- / ...."``.
        """
        return " ".join(text.strip().lower().replace("/", " / ").split())
