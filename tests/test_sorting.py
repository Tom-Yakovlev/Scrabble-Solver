import pytest

from src.core.sorting import sort_words

def test_sort_by_length():
    words = ["CAT", "APPLE", "BAT", "DOG", "CATS"]

    result = sort_words(words, "length")

    assert result == ["APPLE", "CATS", "BAT", "CAT", "DOG"]


def test_sort_by_score():
    words = ["CAT", "QUIZ", "DOG", "JAZZ"]

    result = sort_words(words, "score")

    assert result == ["JAZZ", "QUIZ", "CAT", "DOG"]


def test_sort_does_not_modify_original_list():
    words = ["CAT", "APPLE", "DOG"]
    original = words.copy()

    sort_words(words, "length")

    assert words == original


def test_invalid_sort_option_raises_error():
    words = ["CAT", "DOG"]

    with pytest.raises(ValueError):
        sort_words(words, "invalid")