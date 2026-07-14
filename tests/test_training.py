"""Tests for the training-screen answer confirmation rules."""

from sifry.screens.training import needs_enter


def test_single_word_lusteni_auto_accepts():
    assert not needs_enter("lusteni", "ahoj")


def test_sentences_are_confirmed_with_enter():
    assert needs_enter("lusteni", "ahoj svete")


def test_sifrovani_is_confirmed_with_enter():
    assert needs_enter("sifrovani", "ahoj")
