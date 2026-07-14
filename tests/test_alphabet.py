from sifry.alphabet import ALPHABET26, SQUARE25, normalize


def test_strips_diacritics():
    assert normalize("Žluťoučký kůň") == "zlutoucky kun"


def test_pangram():
    assert (
        normalize("Příliš žluťoučký kůň úpěl ďábelské ódy")
        == "prilis zlutoucky kun upel dabelske ody"
    )


def test_collapses_whitespace_and_punctuation():
    assert normalize("  ahoj,  světe! ") == "ahoj svete"


def test_square25_drops_q():
    assert "q" not in SQUARE25
    assert len(SQUARE25) == 25
    assert set(SQUARE25) | {"q"} == set(ALPHABET26)
