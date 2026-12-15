
import json
from pathlib import Path


class FavoritesStore:
    """Stores and manages the user's favourite Scrabble words."""

    def __init__(self, file_path: Path):
        self._file_path = Path(file_path)
        self._favorites = set()

        self._load()

    def _load(self) -> None:
        """Load existing favourites from the JSON file."""

        if not self._file_path.exists():
            return

        try:
            with open(self._file_path, "r", encoding="utf-8") as file:
                saved_data = json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Favorites file contains invalid JSON: {self._file_path}"
            ) from error

        if not isinstance(saved_data, list):
            raise ValueError("Favorites file must contain a JSON list.")

        for word in saved_data:
            if not isinstance(word, str) or not self._is_valid_word(word):
                raise ValueError(
                    f"Invalid favorite entry in storage: {word}"
                )

            self._favorites.add(word.upper())

    def _save(self) -> None:
        """Save favourites to the JSON file."""

        self._file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self._file_path, "w", encoding="utf-8") as file:
            json.dump(
                sorted(self._favorites),
                file,
                indent=4
            )

    @staticmethod
    def _is_valid_word(word: str) -> bool:
        """Check whether a word contains only English letters."""

        return bool(word) and word.isascii() and word.isalpha()

    def add(self, word: str) -> None:
        """Add a word to favourites."""

        word = word.strip().upper()

        if not self._is_valid_word(word):
            raise ValueError("Favorite must contain alphabetic characters only.")

        self._favorites.add(word)
        self._save()

    def remove(self, word: str) -> None:
        """Remove a word from favourites."""

        word = word.strip().upper()

        if not self._is_valid_word(word):
            raise ValueError("Favorite must contain alphabetic characters only.")

        self._favorites.discard(word)
        self._save()

    def contains(self, word: str) -> bool:
        """Check whether a word is a favourite."""

        return word.strip().upper() in self._favorites

    def get_favorites(self) -> frozenset[str]:
        """Return an immutable collection of favourite words."""

        return frozenset(self._favorites)

    def clear(self) -> None:
        """Remove all favourites and save the empty collection."""

        self._favorites.clear()
        self._save()
