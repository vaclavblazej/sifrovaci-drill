"""Tests for the Phase 2 and 3 principles (binary, ternary, polybius,
keyboard, braille, semaphore, flags, polish cross)."""

import pytest

from sifry.alphabet import ALPHABET26, SQUARE25
from sifry.principles import PRINCIPLES
from sifry.principles.binary import Binary
from sifry.principles.braille import BRAILLE_DOTS, Braille
from sifry.principles.flags import FLAG_COLS, FLAG_PATTERNS, FLAG_ROWS, Flags
from sifry.principles.keyboard import KEY_POSITION, Keyboard
from sifry.principles.numbers import Numbers
from sifry.principles.polish_cross import LETTER_SLOT, PolishCross
from sifry.principles.polybius import Polybius
from sifry.principles.semaphore import SEMAPHORE_ARMS, Semaphore
from sifry.principles.ternary import Ternary


def test_numbers():
    assert Numbers().encode("ahoj") == "1 8 15 10"
    assert Numbers().encode("a z") == "1 / 26"


def test_binary():
    assert Binary().encode("ahoj") == "00001 01000 01111 01010"
    assert Binary().encode("a z") == "00001 / 11010"


def test_ternary():
    assert Ternary().encode("ahoj") == "001 022 120 101"
    assert Ternary().encode("z") == "222"  # 26 in base 3


def test_polybius():
    assert Polybius().encode("ahoj") == "11 23 35 25"
    assert Polybius().encode("a z") == "11 / 55"


def test_polybius_has_no_q():
    with pytest.raises(ValueError):
        Polybius().encode("q")


def test_keyboard():
    assert Keyboard().encode("ahoj") == "2-1 2-6 1-9 2-7"
    assert set(KEY_POSITION) == set(ALPHABET26)


def test_braille_encode():
    assert Braille().encode("ahoj") == "1 / 125 / 135 / 245"
    assert set(BRAILLE_DOTS) == set(ALPHABET26)


def test_braille_render_grid():
    rendered = Braille().render("a")
    assert rendered == "● ·\n· ·\n· ·"


def test_braille_render_word_has_three_rows():
    rendered = str(Braille().render("ahoj"))
    assert len(rendered.splitlines()) == 3


def test_semaphore_encode():
    assert Semaphore().encode("ahoj") == "0-1 1-2 2-3 4-6"
    assert set(SEMAPHORE_ARMS) == set(ALPHABET26)


def test_semaphore_signals_are_unique_position_pairs():
    pairs = [frozenset(arms) for arms in SEMAPHORE_ARMS.values()]
    assert len(set(pairs)) == len(pairs)
    assert all(len(pair) == 2 for pair in pairs)
    # The two unused pairs are the annul and numeral signals.
    assert frozenset({3, 7}) not in pairs
    assert frozenset({4, 5}) not in pairs


def test_semaphore_render_glyphs():
    assert Semaphore().render("a") == "   \n o \n/| "
    assert Semaphore().render("d") == " | \n o \n | "
    assert len(str(Semaphore().render("ahoj")).splitlines()) == 3


def test_polish_cross_encode():
    assert PolishCross().encode("ahoj") == "1-1 3-2 6-1 4-2"
    assert PolishCross().encode("a z") == "1-1 / 9-3"
    assert set(LETTER_SLOT) == set(ALPHABET26)


def test_polish_cross_skips_the_ch_slot():
    # CH occupies cell 3 position 3, so I starts the next cell.
    assert LETTER_SLOT["h"] == (2, 1)
    assert LETTER_SLOT["i"] == (3, 0)


def test_polish_cross_render():
    assert PolishCross().render("a") == "    │\n ●  │\n────┘"
    assert PolishCross().render("n") == "┌───┐\n│  ●│\n└───┘"


def test_flags_encode():
    assert Flags().encode("q") == "celá žlutá"
    assert set(FLAG_PATTERNS) == set(ALPHABET26)


def test_flag_patterns_have_uniform_size_and_known_colors():
    for letter, pattern in FLAG_PATTERNS.items():
        assert len(pattern) == FLAG_ROWS, letter
        assert all(len(row) == FLAG_COLS for row in pattern), letter
        assert set("".join(pattern)) <= set("rwbyk."), letter


def test_flags_render_rows():
    rendered = Flags().render("ahoj")
    assert len(rendered.plain.splitlines()) == FLAG_ROWS


def test_letter_orders_cover_their_alphabet():
    for principle in PRINCIPLES.values():
        expected = SQUARE25 if principle.id == "polybius" else ALPHABET26
        assert sorted(principle.letter_order) == sorted(expected), principle.id


def test_implemented_principles_encode_the_alphabet():
    for principle in PRINCIPLES.values():
        if not principle.implemented:
            continue
        letters = principle.letter_order
        assert principle.encode(letters)  # must not raise
        assert principle.render(letters) is not None


def test_morse_confusables_find_the_mirror_code():
    from sifry.principles.morse import Morse

    # a = ".-" mirrors n = "-." — the classic Morse swap.
    assert "n" in Morse().confusable_with("a", "etinmsur")


def test_confusables_exclude_the_letter_itself():
    for principle in PRINCIPLES.values():
        if not principle.implemented:
            continue
        letters = principle.letter_order[:8]
        confusable = principle.confusable_with(letters[-1], letters)
        assert letters[-1] not in confusable
        assert 0 < len(confusable) <= 2
        assert set(confusable) <= set(letters)
