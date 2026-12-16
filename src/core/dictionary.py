
from pathlib import Path


class Dictionary:
    """Loads and provides access to a Scrabble word dictionary."""

    def __init__(self, file_path: Path):
        self._words = set()
        self._load(file_path)
        self._words_by_length = self._build_length_index()

    def _load(self, file_path: Path) -> None:
        """Load and validate words from a text file."""

        with open(file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                word = line.strip().upper()

                # Ignore blank lines.
                if not word:
                    continue

                # Only alphabetic entries are permitted.
                if not word.isalpha():
                    raise ValueError(
                        f"Invalid dictionary entry on line {line_number}: {word}"
                    )

                self._words.add(word)

    def _build_length_index(self) -> dict[int, tuple[str, ...]]:
        """Group dictionary words by length and sort them alphabetically."""

        words_by_length = {}

        for word in self._words:
            word_length = len(word)

            if word_length not in words_by_length:
                words_by_length[word_length] = []

            words_by_length[word_length].append(word)

        return {
            length: tuple(sorted(words))
            for length, words in words_by_length.items()
        }

    def contains(self, word: str) -> bool:
        """Check whether a word exists in the dictionary."""

        return word.strip().upper() in self._words

    @property
    def word_count(self) -> int:
        """Return the number of unique words in the dictionary."""

        return len(self._words)

    def get_words(self) -> frozenset[str]:
        """Return an immutable collection of dictionary words."""

        return frozenset(self._words)

    def iter_words(self):
        """Iterate over dictionary words without copying the collection."""

        return iter(self._words)

    def iter_words_by_length(self):
        """Iterate over dictionary words from shortest to longest."""

        for length in sorted(self._words_by_length):
            yield from self._words_by_length[length]