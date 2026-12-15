
from pathlib import Path

from src.core.dictionary import Dictionary


def test_loads_csw24_dictionary():
    dictionary_path = Path("data") / "CSW24.txt"

    dictionary = Dictionary(dictionary_path)

    assert dictionary.word_count == 280887


def test_csw24_contains_known_words():
    dictionary_path = Path("data") / "CSW24.txt"

    dictionary = Dictionary(dictionary_path)

    assert dictionary.contains("SCRABBLE")
    assert dictionary.contains("PYTHON")
    assert dictionary.contains("QUIZZES")


def test_csw24_rejects_nonexistent_words():
    dictionary_path = Path("data") / "CSW24.txt"

    dictionary = Dictionary(dictionary_path)

    assert not dictionary.contains("NOTAREALWORD")
