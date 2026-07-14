"""Tests for the šifrování direction: encoded-input normalization and
which principles support it."""

from sifry.principles import PRINCIPLES
from sifry.principles.morse import Morse


def test_normalize_encoded_is_lenient_about_spacing():
    morse = Morse()
    expected = morse.normalize_encoded(morse.encode("ahoj"))
    assert morse.normalize_encoded(".-/..../---/.---") == expected
    assert morse.normalize_encoded("  .- /  .... / --- / .---  ") == expected
    assert morse.normalize_encoded(".- / .... / --- / .-") != expected


def test_normalize_encoded_word_separator():
    morse = Morse()
    expected = morse.normalize_encoded(morse.encode("a b"))
    assert morse.normalize_encoded(".- // -...") == expected


def test_flags_are_not_encodable():
    assert not PRINCIPLES["flags"].encodable


def test_other_implemented_principles_are_encodable():
    for principle in PRINCIPLES.values():
        if principle.implemented and principle.id != "flags":
            assert principle.encodable, principle.id


def test_encodable_principles_have_typeable_encodings():
    typeable = set("abcdefghijklmnopqrstuvwxyz0123456789 .-/")
    for principle in PRINCIPLES.values():
        if not (principle.implemented and principle.encodable):
            continue
        encoded = principle.encode(principle.letter_order)
        assert set(encoded) <= typeable, (principle.id, set(encoded) - typeable)
