import pytest

from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver
from src.core.sorting import sort_words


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


def test_filters_by_minimum_word_length(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA", "CATE"]
    )

    results = solver.find_words("CATE", min_length=3)

    assert results == ["CATE", "ATE", "EAT", "TEA"]


def test_filters_by_maximum_word_length(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA", "CATE"]
    )

    results = solver.find_words("CATE", max_length=3)

    assert results == ["ATE", "EAT", "TEA", "AT", "TA"]


def test_filters_by_minimum_and_maximum_word_length(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA", "CATE"]
    )

    results = solver.find_words(
        "CATE",
        min_length=3,
        max_length=3
    )

    assert results == ["ATE", "EAT", "TEA"]


def test_default_minimum_word_length_is_two(tmp_path):
    solver = create_solver(
        tmp_path,
        ["A", "I", "AT", "ATE"]
    )

    results = solver.find_words("ATE")

    assert results == ["ATE", "AT"]


def test_default_maximum_word_length_is_unrestricted(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA"]
    )

    results = solver.find_words("ATE")

    assert results == ["ATE", "EAT", "TEA", "AT"]


def test_rejects_minimum_length_greater_than_maximum(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    with pytest.raises(ValueError):
        solver.find_words("ATE", min_length=4, max_length=3)


def test_rejects_invalid_word_length_values(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    with pytest.raises(ValueError):
        solver.find_words("ATE", min_length=0)

    with pytest.raises(ValueError):
        solver.find_words("ATE", max_length=0)

    with pytest.raises(ValueError):
        solver.find_words("ATE", min_length=2.5)

    with pytest.raises(ValueError):
        solver.find_words("ATE", max_length=2.5)

    with pytest.raises(ValueError):
        solver.find_words("ATE", min_length=True)

def test_filters_by_prefix(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CAT", "CATS", "CAR", "BAT", "CAST"]
    )

    results = solver.find_words("CATSAR", prefix="CA")

    assert results == ["CAST", "CATS", "CAR", "CAT"]


def test_filters_by_suffix(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CAT", "BAT", "RAT", "CATS", "CAR"]
    )

    results = solver.find_words("CATSBAR", suffix="AT")

    assert results == ["BAT", "CAT", "RAT"]


def test_filters_by_prefix_and_suffix(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CAT", "CAR", "CART", "BAT", "CATS"]
    )

    results = solver.find_words(
        "CATRS",
        prefix="CA",
        suffix="T"
    )

    assert results == ["CART", "CAT"]


def test_prefix_and_suffix_are_case_insensitive(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CATS", "CARS", "BATS"]
    )

    results = solver.find_words(
        "CATS R".replace(" ", ""),
        prefix="ca",
        suffix="s"
    )

    assert results == ["CARS", "CATS"]


def test_empty_prefix_and_suffix_do_not_filter(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA"]
    )

    assert solver.find_words("ATE", prefix="", suffix="") == [
        "ATE", "EAT", "TEA", "AT"
    ]


def test_rejects_invalid_prefix_and_suffix(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    with pytest.raises(ValueError):
        solver.find_words("ATE", prefix="A1")

    with pytest.raises(ValueError):
        solver.find_words("ATE", suffix="!")

    with pytest.raises(ValueError):
        solver.find_words("ATE", prefix="É")

def test_filters_by_required_letters(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CAT", "CAR", "CART", "BAT", "CAST"]
    )

    results = solver.find_words(
        "CATRSB",
        required_letters="CA"
    )

    assert results == ["CART", "CAST", "CAR", "CAT"]


def test_required_letters_respect_repeated_letters(tmp_path):
    solver = create_solver(
        tmp_path,
        ["HELLO", "HELP", "LILAC", "LONE"]
    )

    results = solver.find_words(
        "HELLOPICA",
        required_letters="LL"
    )

    assert results == ["HELLO", "LILAC"]


def test_filters_by_exact_sequence(tmp_path):
    solver = create_solver(
        tmp_path,
        ["FLYING", "LOVELY", "LONELY", "LILAC"]
    )

    results = solver.find_words(
        "FLYINGOELNV",
        required_letters="LY",
        exact_sequence=True
    )

    assert results == ["FLYING", "LONELY", "LOVELY"]


def test_exact_sequence_is_case_insensitive(tmp_path):
    solver = create_solver(
        tmp_path,
        ["FLYING", "LOVELY", "LILAC"]
    )

    results = solver.find_words(
        "FLYINGOELV",
        required_letters="ly",
        exact_sequence=True
    )

    assert results == ["FLYING", "LOVELY"]


def test_empty_required_letters_do_not_filter(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA"]
    )

    results = solver.find_words(
        "ATE",
        required_letters="",
        exact_sequence=False
    )

    assert results == ["ATE", "EAT", "TEA", "AT"]


def test_rejects_invalid_required_letters(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    with pytest.raises(ValueError):
        solver.find_words("ATE", required_letters="A1")

    with pytest.raises(ValueError):
        solver.find_words("ATE", required_letters="É")


def test_rejects_invalid_exact_sequence_option(tmp_path):
    solver = create_solver(tmp_path, ["AT", "ATE"])

    with pytest.raises(ValueError):
        solver.find_words(
            "ATE",
            required_letters="AT",
            exact_sequence="yes"
        )

def test_iter_matching_words_returns_shortest_words_first(tmp_path):
    solver = create_solver(
        tmp_path,
        ["BANANA", "CAT", "APPLE", "BE", "BAT"]
    )

    results = list(solver.iter_matching_words("BANANACLEPPT"))

    assert results == [
        "BE",
        "BAT",
        "CAT",
        "APPLE",
        "BANANA",
    ]


def test_iter_matching_words_sorts_alphabetically_within_each_length(tmp_path):
    solver = create_solver(
        tmp_path,
        ["DOG", "CAT", "BAT", "AT", "TA"]
    )

    results = list(solver.iter_matching_words("DOGCATB"))

    assert results == [
        "AT",
        "TA",
        "BAT",
        "CAT",
        "DOG",
    ]


def test_iter_matching_words_respects_search_filters(tmp_path):
    solver = create_solver(
        tmp_path,
        ["CAT", "CAR", "CART", "BAT", "CATS"]
    )

    results = list(
        solver.iter_matching_words(
            "CATRS",
            prefix="CA",
            suffix="T",
            min_length=3,
        )
    )

    assert results == ["CAT", "CART"]


def test_iter_matching_words_returns_iterator(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT"]
    )

    results = solver.iter_matching_words("ATE")

    assert iter(results) is results
    assert next(results) == "AT"
    assert next(results) == "ATE"

def test_iter_matching_words_stops_when_cancelled(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "ATE", "EAT", "TEA", "CAT"]
    )

    results = list(
        solver.iter_matching_words(
            "ATEC",
            should_cancel=lambda: True,
        )
    )

    assert results == []


def test_iter_matching_words_can_be_cancelled_mid_search(tmp_path):
    solver = create_solver(
        tmp_path,
        ["AT", "TA", "ATE", "EAT", "TEA"]
    )

    checks = 0

    def should_cancel():
        nonlocal checks
        checks += 1
        return checks > 2

    results = list(
        solver.iter_matching_words(
            "ATE",
            should_cancel=should_cancel,
        )
    )

    assert results == ["AT", "TA"]