import pytest

from game import Game


def test_word_is_lowercased_and_masked():
    g = Game("Apple", 3)
    assert g.word == "apple"
    assert g.masked_word == "_ _ _ _ _"


def test_correct_guess_reveals_letter():
    g = Game("Apple", 3)
    assert g.guess("A") == "correct"  # uppercase input is accepted
    assert g.masked_word == "a _ _ _ _"
    assert g.tries_left == 3


def test_wrong_guess_costs_a_try():
    g = Game("Apple", 3)
    assert g.guess("z") == "wrong"
    assert g.tries_left == 2


def test_repeated_guess_does_not_cost_a_try():
    g = Game("Apple", 3)
    g.guess("z")
    assert g.guess("z") == "already_guessed"
    assert g.tries_left == 2


def test_invalid_guesses():
    g = Game("Apple", 3)
    assert g.guess("1") == "invalid"
    assert g.guess("ab") == "invalid"
    assert g.guess("") == "invalid"
    assert g.tries_left == 3


def test_win():
    g = Game("Apple", 3)
    for ch in "aple":
        g.guess(ch)
    assert g.is_won()
    assert not g.is_lost()


def test_loss():
    g = Game("cat", 2)
    g.guess("x")
    g.guess("y")
    assert g.is_lost()
    assert not g.is_won()


def test_invalid_constructor_arguments():
    with pytest.raises(ValueError):
        Game("", 3)
    with pytest.raises(ValueError):
        Game("cat", 0)
