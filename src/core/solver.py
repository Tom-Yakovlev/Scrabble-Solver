from collections.abc import Callable, Iterator

from src.core.dictionary import Dictionary
from src.core.scoring import calculate_score


class ScrabbleSolver:
    """Finds valid Scrabble words from a collection of available letters."""

    def __init__(self, dictionary: Dictionary):
        self._dictionary = dictionary

    def iter_matching_words(
        self,
        letters: str,
        sort_by: str = "length",
        min_length: int = 2,
        max_length: int | None = None,
        prefix: str = "",
        suffix: str = "",
        required_letters: str = "",
        exact_sequence: bool = False,
        should_cancel: Callable[[], bool] | None = None,
        ) -> Iterator[str]:
        """Yield matching words from shortest to longest."""

        letters = letters.upper()

        if not letters.isascii() or not letters.isalpha():
            raise ValueError("Input must contain alphabetic characters only.")

        if sort_by not in ("length", "score"):
            raise ValueError("Sort option must be 'length' or 'score'.")

        if not isinstance(min_length, int) or isinstance(min_length, bool):
            raise ValueError("Minimum word length must be an integer.")

        if min_length < 1:
            raise ValueError("Minimum word length must be at least 1.")

        if max_length is not None:
            if not isinstance(max_length, int) or isinstance(max_length, bool):
                raise ValueError("Maximum word length must be an integer.")

            if max_length < 1:
                raise ValueError("Maximum word length must be at least 1.")

            if min_length > max_length:
                raise ValueError(
                    "Minimum word length cannot exceed maximum word length."
                )
        
        if not isinstance(prefix, str) or not prefix.isascii():
            raise ValueError("Prefix must contain ASCII letters only.")

        if not isinstance(suffix, str) or not suffix.isascii():
            raise ValueError("Suffix must contain ASCII letters only.")

        if prefix and not prefix.isalpha():
            raise ValueError("Prefix must contain alphabetic characters only.")

        if suffix and not suffix.isalpha():
            raise ValueError("Suffix must contain alphabetic characters only.")

        prefix = prefix.upper()
        suffix = suffix.upper()

        if not isinstance(required_letters, str):
            raise ValueError("Required letters must be a string.")

        if not required_letters.isascii():
            raise ValueError("Required letters must contain ASCII characters only.")

        if required_letters and not required_letters.isalpha():
            raise ValueError("Required letters must contain alphabetic characters only.")

        if not isinstance(exact_sequence, bool):
            raise ValueError("Exact sequence option must be a Boolean.")

        required_letters = required_letters.upper()

        # Count the available letters.
        available = [0] * 26

        for char in letters:
            index = ord(char) - ord("A")
            available[index] += 1

        required_counts = [0] * 26

        for char in required_letters:
            required_counts[ord(char) - ord("A")] += 1
        
        # Examine dictionary words from shortest to longest.
        for word in self._dictionary.iter_words_by_length():

            # Stop searching if cancellation has been requested.
            if should_cancel is not None and should_cancel():
                return

            word_length = len(word)

            # Apply prefix and suffix filters.
            if prefix and not word.startswith(prefix):
                continue

            if suffix and not word.endswith(suffix):
                continue
            
            # Apply exact-sequence filter.
            if exact_sequence and required_letters:
                if required_letters not in word:
                    continue

            if word_length < max(2, min_length):
                continue

            if word_length > len(letters):
                continue

            if max_length is not None and word_length > max_length:
                continue

            counts = [0] * 26
            valid = True

            for char in word:
                index = ord(char) - ord("A")
                counts[index] += 1

                # Reject immediately if a letter is unavailable.
                if counts[index] > available[index]:
                    valid = False
                    break

            # Check whether the word contains all required letters.
            if valid and required_letters and not exact_sequence:
                valid = all(
                    counts[index] >= required_counts[index]
                    for index in range(26)
                )

            # Yield every valid matching word.
            if valid:
                yield word

    def find_words(
        self,
        letters: str,
        sort_by: str = "length",
        min_length: int = 2,
        max_length: int | None = None,
        prefix: str = "",
        suffix: str = "",
        required_letters: str = "",
        exact_sequence: bool = False,
    ) -> list[str]:
        """Find matching words and return them in the requested order."""

        matching_words = list(
            self.iter_matching_words(
                letters,
                sort_by=sort_by,
                min_length=min_length,
                max_length=max_length,
                prefix=prefix,
                suffix=suffix,
                required_letters=required_letters,
                exact_sequence=exact_sequence,
            )
        )

        if sort_by == "length":
            matching_words.sort(
                key=lambda word: (-len(word), word)
            )

        elif sort_by == "score":
            matching_words.sort(
                key=lambda word: (
                    -calculate_score(word),
                    -len(word),
                    word,
                )
            )

        return matching_words