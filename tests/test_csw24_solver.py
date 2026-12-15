
from collections import Counter
from pathlib import Path

import pytest

from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver


@pytest.fixture(scope="module")
def csw24_solver():
    """Create a solver using the full CSW24 dictionary."""

    project_root = Path(__file__).resolve().parents[1]
    dictionary_path = project_root / "data" / "CSW24.txt"

    dictionary = Dictionary(dictionary_path)

    return ScrabbleSolver(dictionary)


def test_finds_words_using_full_csw24_dictionary(csw24_solver):
    results = csw24_solver.find_words("AEINRST")

    assert len(results) > 0


def test_all_results_are_constructible(csw24_solver):
    letters = "AEINRST"
    available_letters = Counter(letters)

    results = csw24_solver.find_words(letters)

    for word in results:
        required_letters = Counter(word)

        assert not (required_letters - available_letters), (
            f"{word} requires letters that were not supplied."
        )


def test_all_results_are_sorted(csw24_solver):
    results = csw24_solver.find_words("AEINRST")

    expected_order = sorted(
        results,
        key=lambda word: (-len(word), word)
    )

    assert results == expected_order


def test_repeated_letters_are_handled_with_full_dictionary(csw24_solver):
    letters = "TTOO"
    available_letters = Counter(letters)

    results = csw24_solver.find_words(letters)

    assert len(results) > 0

    for word in results:
        required_letters = Counter(word)

        assert not (required_letters - available_letters)
