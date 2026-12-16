
import pytest

from src.core.dictionary import Dictionary


def test_loads_words_from_file(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA\nCHERRY\n")

    dictionary = Dictionary(dictionary_file)

    assert dictionary.contains("APPLE")
    assert dictionary.contains("BANANA")
    assert dictionary.contains("CHERRY")


def test_lookup_is_case_insensitive(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA\n")

    dictionary = Dictionary(dictionary_file)

    assert dictionary.contains("apple")
    assert dictionary.contains("Apple")
    assert dictionary.contains("APPLE")


def test_returns_false_for_unknown_words(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA\n")

    dictionary = Dictionary(dictionary_file)

    assert not dictionary.contains("ORANGE")


def test_ignores_blank_lines(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\n\nBANANA\n\n")

    dictionary = Dictionary(dictionary_file)

    assert dictionary.contains("APPLE")
    assert dictionary.contains("BANANA")
    assert dictionary.word_count == 2


def test_removes_duplicate_entries(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA\nAPPLE\n")

    dictionary = Dictionary(dictionary_file)

    assert dictionary.word_count == 2


def test_rejects_invalid_entries(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA123\nCHERRY\n")

    with pytest.raises(ValueError, match="line 2"):
        Dictionary(dictionary_file)


def test_word_count(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nBANANA\nCHERRY\n")

    dictionary = Dictionary(dictionary_file)

    assert dictionary.word_count == 3


def test_missing_dictionary_file_raises_error(tmp_path):
    dictionary_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        Dictionary(dictionary_file)

def test_iter_words_by_length_returns_shortest_words_first(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("BANANA\nCAT\nAPPLE\nBE\n")

    dictionary = Dictionary(dictionary_file)

    assert list(dictionary.iter_words_by_length()) == [
        "BE",
        "CAT",
        "APPLE",
        "BANANA",
    ]


def test_iter_words_by_length_sorts_words_alphabetically(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("DOG\nCAT\nBAT\n")

    dictionary = Dictionary(dictionary_file)

    assert list(dictionary.iter_words_by_length()) == [
        "BAT",
        "CAT",
        "DOG",
    ]


def test_iter_words_by_length_includes_every_word_once(tmp_path):
    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("APPLE\nCAT\nDOG\nAPPLE\nBE\n")

    dictionary = Dictionary(dictionary_file)

    words = list(dictionary.iter_words_by_length())

    assert len(words) == dictionary.word_count
    assert set(words) == dictionary.get_words()