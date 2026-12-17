
from collections.abc import Iterable

from src.core.scoring import calculate_score


def sort_words(words: Iterable[str], sort_by: str) -> list[str]:
    """Return words sorted according to the selected sorting method."""

    sorted_words = list(words)

    if sort_by == "length":
        sorted_words.sort(
            key=lambda word: (-len(word), word)
        )

    elif sort_by == "score":
        sorted_words.sort(
            key=lambda word: (
                -calculate_score(word),
                -len(word),
                word,
            )
        )

    else:
        raise ValueError("Sort option must be 'length' or 'score'.")

    return sorted_words
