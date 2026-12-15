
import pytest

from src.core.scoring import calculate_score


def test_calculates_basic_word_score():
    assert calculate_score("CAT") == 5


def test_calculates_high_value_word_score():
    assert calculate_score("QUIZ") == 22


def test_calculates_score_case_insensitively():
    assert calculate_score("quiz") == 22


def test_calculates_score_for_repeated_letters():
    assert calculate_score("HELLO") == 8


def test_rejects_non_alphabetic_input():
    with pytest.raises(ValueError):
        calculate_score("CAT123")
