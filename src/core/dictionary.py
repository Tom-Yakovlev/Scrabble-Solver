
from pathlib import Path


class Dictionary:
    """Loads and provides access to a Scrabble word dictionary."""

    def __init__(self, file_path: Path):
        self._words = set()
        self._load(file_path)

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