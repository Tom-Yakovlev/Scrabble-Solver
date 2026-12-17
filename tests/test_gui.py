
import pytest

from PySide6.QtCore import Qt

from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver
from src.gui.main_window import MainWindow
from src.storage.favorites import FavoritesStore


@pytest.fixture
def window(qtbot, tmp_path):
    """Create a main window using a small temporary dictionary."""

    dictionary_path = tmp_path / "dictionary.txt"
    dictionary_path.write_text(
        "ACT\nAT\nCAT\nTAC\n",
        encoding="utf-8"
    )

    dictionary = Dictionary(dictionary_path)
    solver = ScrabbleSolver(dictionary)

    favorites_path = tmp_path / "favorites.json"
    favorites = FavoritesStore(favorites_path)

    main_window = MainWindow(solver, favorites)

    qtbot.addWidget(main_window)
    main_window.show()

    return main_window


def test_main_window_opens(window):
    """Verify that the main application window opens."""

    assert window.isVisible()
    assert window.windowTitle() == "Scrabble Solver"



def test_search_displays_matching_words(qtbot, window):
    """Verify that searching displays matching dictionary words."""

    qtbot.keyClicks(window.letter_input, "CAT")
    qtbot.mouseClick(
        window.search_button,
        Qt.MouseButton.LeftButton
    )

    # Wait until the background search has completed.
    qtbot.waitUntil(
        lambda: not window._search_in_progress,
        timeout=5000
    )

    assert window.results_table.rowCount() == 4

    displayed_words = {
        window.results_table.item(row, 0).text()
        for row in range(window.results_table.rowCount())
    }

    assert displayed_words == {"ACT", "AT", "CAT", "TAC"}

def test_clear_button_clears_all_tile_racks(window, qtbot):
    window.letter_input.setText("CAT")
    window.prefix_input.setText("C")
    window.suffix_input.setText("T")
    window.required_letters_input.setText("A")

    qtbot.mouseClick(window.clear_button, Qt.MouseButton.LeftButton)

    assert window.letter_input.text() == ""
    assert window.prefix_input.text() == ""
    assert window.suffix_input.text() == ""
    assert window.required_letters_input.text() == ""