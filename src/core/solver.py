
from collections import Counter

from src.core.dictionary import Dictionary

from src.core.scoring import calculate_score


class ScrabbleSolver:
    """Finds valid Scrabble words from a collection of available letters."""

    def __init__(self, dictionary: Dictionary):
        self._dictionary = dictionary

    
    def find_words(self, letters: str, sort_by: str = "length") -> list[str]:
        """Find constructible words and sort them by length or Scrabble score."""

        letters = letters.upper()

        if not letters.isalpha():
            raise ValueError("Input must contain alphabetic characters only.")

        if sort_by not in ("length", "score"):
            raise ValueError("Sort option must be 'length' or 'score'.")

        available_letters = Counter(letters)

        matching_words = []

        for word in self._dictionary.get_words():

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

