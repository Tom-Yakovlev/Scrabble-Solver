
from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver


def create_solver(tmp_path, words):
    """Create a solver using a temporary test dictionary."""

    dictionary_file = tmp_path / "test_dictionary.txt"
    dictionary_file.write_text("\n".join(words))

    dictionary = Dictionary(dictionary_file)

    return ScrabbleSolver(dictionary)


def test_finds_constructible_words(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA", "A", "T"]
    )

    results = solver.find_words("ATE")

    assert results == ["ATE", "EAT", "TEA", "AT"]


def test_does_not_use_letters_more_than_once(tmp_path):
    solver = create_solver(
        tmp_path,
        ["TO", "TOO", "TOOT", "TOTO"]
    )

    results = solver.find_words("TOO")

    assert results == ["TOO", "TO"]


def test_supports_repeated_input_letters(tmp_path):
    solver = create_solver(
        tmp_path,
        ["TO", "TOO", "TOOT", "TOTO"]
    )

    results = solver.find_words("TTOO")

    assert results == ["TOOT", "TOTO", "TOO", "TO"]


def test_lookup_is_case_insensitive(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA"]
    )

    assert solver.find_words("ate") == ["ATE", "EAT", "TEA", "AT"]


def test_excludes_single_letter_words(tmp_path):
    solver = create_solver(
        tmp_path,
        ["A", "I", "AT"]
    )

    results = solver.find_words("AT")

    assert "A" not in results
    assert "I" not in results
    assert results == ["AT"]


def test_returns_empty_list_when_no_words_match(tmp_path):
    solver = create_solver(
        tmp_path,
        ["APPLE", "BANANA", "CHERRY"]
    )

    assert solver.find_words("XYZ") == []


def test_results_are_sorted_by_length_then_alphabetically(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"]
    )

    results = solver.find_words("CATE")

    assert results == ["ATE", "CAT", "EAT", "TEA", "AT", "TA"]


def test_rejects_non_alphabetic_input(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    import pytest

    with pytest.raises(ValueError):
        solver.find_words("A1T")


def test_sorts_by_scrabble_score(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CAT"]
    )

    results = solver.find_words("CATE", sort_by="score")

    assert results == ["CAT", "ATE", "EAT", "TEA", "AT", "TA"]


def test_rejects_invalid_sort_option(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    import pytest

    with pytest.raises(ValueError):
        solver.find_words("ATE", sort_by="invalid")
