from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter

from src.core.dictionary import Dictionary
from src.core.scoring import calculate_score
from src.core.solver import ScrabbleSolver


def original_find_words(dictionary, letters, sort_by="length"):
    """Reproduce the original Counter-based search algorithm."""

    letters = letters.upper()

    available_letters = Counter(letters)
    matching_words = []

    for word in dictionary.get_words():
        if len(word) < 2:
            continue

        word_letters = Counter(word)

        if all(
            word_letters[letter] <= available_letters[letter]
            for letter in word_letters
        ):
            matching_words.append(word)

    if sort_by == "length":
        matching_words.sort(key=lambda word: (-len(word), word))

    elif sort_by == "score":
        matching_words.sort(
            key=lambda word: (
                -calculate_score(word),
                -len(word),
                word
            )
        )

    return matching_words


def benchmark(function, repetitions=3):
    """Return the median execution time and final results."""

    times = []
    results = None

    for _ in range(repetitions):
        start = perf_counter()
        results = function()
        elapsed = perf_counter() - start
        times.append(elapsed)

    return median(times), results


def main():
    print("Loading dictionary...")

    dictionary = Dictionary(Path("data/CSW24.txt"))
    solver = ScrabbleSolver(dictionary)

    print(f"Dictionary entries: {dictionary.word_count:,}")
    print("Dictionary loaded.")
    print()

    test_inputs = [
        "AEINRST",
        "TOMYAKOVLEV",
        "ABCDEFGHIJKLM",
    ]

    for letters in test_inputs:
        print("=" * 55)
        print(f"Input letters: {letters}")
        print("Running benchmarks...")

        old_time, old_results = benchmark(
            lambda: original_find_words(dictionary, letters)
        )

        new_time, new_results = benchmark(
            lambda: solver.find_words(letters)
        )

        # Verify that both algorithms produce identical results.
        assert old_results == new_results, (
            f"Results differ for input: {letters}"
        )

        print(f"Matching words: {len(new_results):,}")
        print(f"Original algorithm: {old_time:.4f} seconds")
        print(f"Optimized algorithm: {new_time:.4f} seconds")

        if new_time > 0:
            speedup = old_time / new_time
            print(f"Speed improvement: {speedup:.2f}x")

        print()


if __name__ == "__main__":
    main()
