
import os
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon

from src.core.dictionary import Dictionary
from src.core.solver import ScrabbleSolver
from src.gui.main_window import MainWindow
from src.storage.favorites import FavoritesStore
from src.gui.theme import APP_STYLESHEET


def main():
    """Start the Scrabble Solver application."""

    app = QApplication(sys.argv)

    app.setOrganizationName("ScrabbleSolver")
    app.setApplicationName("ScrabbleSolver")

    app.setStyleSheet(APP_STYLESHEET)

    # Locate the project and dictionary.
    if getattr(sys, "frozen", False):
        application_root = Path(sys._MEIPASS)
    else:
        application_root = Path(__file__).resolve().parent.parent

    dictionary_path = application_root / "data" / "CSW24.txt"

    icon_path = application_root / "assets" / "scrabble_solver.ico"

    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    # Locate the user's local application data directory.
    app_data_path = Path(
        os.environ.get("LOCALAPPDATA", Path.home())
    ) / "ScrabbleSolver"

    favorites_path = app_data_path / "favorites.json"

    # Load the dictionary.
    try:
        dictionary = Dictionary(dictionary_path)
    except (FileNotFoundError, ValueError) as error:
        QMessageBox.critical(
            None,
            "Dictionary Error",
            f"Unable to load the CSW24 dictionary:\n{error}"
        )
        return

    # Load favourites.
    try:
        favorites = FavoritesStore(favorites_path)
    except (ValueError, OSError) as error:
        QMessageBox.critical(
            None,
            "Favorites Error",
            f"Unable to load saved favourites:\n{error}"
        )
        return

    # Initialize the solver.
    solver = ScrabbleSolver(dictionary)

    # Create the main window.
    window = MainWindow(solver, favorites)
    window.setWindowIcon(QIcon(str(icon_path)))
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
