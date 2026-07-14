from sifry.alphabet import ALPHABET26
from sifry.principles.morse import MORSE_TABLE, Morse


def test_encode_word():
    assert Morse().encode("ahoj") == ".- / .... / --- / .---"


def test_encode_words_separator():
    assert Morse().encode("a b") == ".- // -..."


def test_table_covers_alphabet_and_digits():
    for c in ALPHABET26 + "0123456789":
        assert c in MORSE_TABLE


def test_letter_order_is_full_alphabet():
    assert sorted(Morse.letter_order) == sorted(ALPHABET26)
