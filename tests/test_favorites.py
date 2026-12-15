
import json

import pytest

from src.storage.favorites import FavoritesStore


def test_starts_with_empty_favorites_when_file_does_not_exist(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)

    assert favorites.get_favorites() == frozenset()


def test_adds_favorite(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)
    favorites.add("SCRABBLE")

    assert favorites.contains("SCRABBLE")


def test_normalizes_favorites_to_uppercase(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)
    favorites.add("scrabble")

    assert favorites.contains("SCRABBLE")
    assert favorites.contains("scrabble")


def test_does_not_add_duplicates(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)
    favorites.add("SCRABBLE")
    favorites.add("scrabble")

    assert len(favorites.get_favorites()) == 1


def test_removes_favorite(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)
    favorites.add("SCRABBLE")
    favorites.remove("SCRABBLE")

    assert not favorites.contains("SCRABBLE")


def test_persists_favorites_between_instances(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    first_store = FavoritesStore(favorites_file)
    first_store.add("SCRABBLE")
    first_store.add("QUIZZES")

    second_store = FavoritesStore(favorites_file)

    assert second_store.contains("SCRABBLE")
    assert second_store.contains("QUIZZES")


def test_saves_favorites_as_json(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)
    favorites.add("SCRABBLE")

    with open(favorites_file, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == ["SCRABBLE"]


def test_rejects_non_alphabetic_favorites(tmp_path):
    favorites_file = tmp_path / "favorites.json"

    favorites = FavoritesStore(favorites_file)

    with pytest.raises(ValueError):
        favorites.add("SCRABBLE123")


def test_rejects_corrupted_json(tmp_path):
    favorites_file = tmp_path / "favorites.json"
    favorites_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError):
        FavoritesStore(favorites_file)


def test_clears_all_favorites(tmp_path):
    favorites_file = tmp_path / "favorites.json"
    favorites = FavoritesStore(favorites_file)

    favorites.add("SCRABBLE")
    favorites.add("QUIZZES")

    favorites.clear()

    assert favorites.get_favorites() == frozenset()


def test_clearing_favorites_persists_between_instances(tmp_path):
    favorites_file = tmp_path / "favorites.json"
    favorites = FavoritesStore(favorites_file)

    favorites.add("SCRABBLE")
    favorites.clear()

    second_store = FavoritesStore(favorites_file)

    assert second_store.get_favorites() == frozenset()
