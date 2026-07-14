from sifry.alphabet import ALPHABET26, SQUARE25, FREQUENCY_ORDER
from sifry.words import indexed_words, load_words, words_from_letters


def test_word_list_is_large_and_normalized():
    words = load_words()
    assert len(words) >= 2500
    for word in words[:100]:
        assert word.answer
        assert set(word.answer) <= set(ALPHABET26)


def test_word_list_is_frequency_ordered():
    # The most frequent Czech words come first.
    first = [w.display for w in load_words()[:20]]
    assert "jsem" in first or "tak" in first


def test_words_from_letters():
    words = load_words()
    subset = words_from_letters(words, "aost")
    assert subset
    assert all(set(w.answer) <= set("aost") for w in subset)


def test_indexed_words_need_and_rank():
    indexed = indexed_words(FREQUENCY_ORDER)
    positions = {letter: i for i, letter in enumerate(FREQUENCY_ORDER)}
    for iw in indexed[:200]:
        assert iw.need == 1 + max(positions[c] for c in set(iw.word.answer))
        assert load_words()[iw.rank] == iw.word
    ranks = [iw.rank for iw in indexed]
    assert ranks == sorted(ranks)  # frequency order preserved


def test_indexed_words_drop_unspellable():
    # The 25-letter square has no Q, so words with Q must be dropped.
    indexed = indexed_words(SQUARE25)
    assert indexed
    assert all("q" not in iw.word.answer for iw in indexed)
