from PySide6.QtGui import QRegularExpressionValidator
from PySide6.QtGui import QKeySequence
from PySide6.QtCore import QRegularExpression
from PySide6.QtCore import Qt, QSettings

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QCheckBox,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QMenu,
)

from src.core.solver import ScrabbleSolver
from src.core.scoring import calculate_score
from src.storage.favorites import FavoritesStore
from src.gui.favorites_dialog import FavoritesDialog
import time


class MainWindow(QMainWindow):
    """Main window for the Scrabble Solver application."""

    def __init__(
        self,
        solver: ScrabbleSolver,
        favorites: FavoritesStore
    ):
        super().__init__()

        self._solver = solver
        self._favorites = favorites
        self._current_results = []

        self._settings = QSettings()

        self.setWindowTitle("Scrabble Solver")
        self.setMinimumSize(700, 500)
        self.resize(850, 650)

        self._setup_ui()
        self._restore_settings()


    def _setup_ui(self):
        """Create the main application interface."""

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Application title.
        title = QLabel("Scrabble Solver")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title)

        # Instructions.
        instructions = QLabel(
            "Enter your available letters to find valid Scrabble words."
        )
        layout.addWidget(instructions)

        # Letter input and search button.
        input_layout = QHBoxLayout()

        self.letter_input = QLineEdit()
        self.letter_input.setPlaceholderText("Enter your letters...")
        input_layout.addWidget(self.letter_input)

        # Restrict input to alphabetic characters.
        letter_validator = QRegularExpressionValidator(
            QRegularExpression("[A-Za-z]*")
        )

        self.letter_input.setValidator(letter_validator)

        self.search_button = QPushButton("Search")
        input_layout.addWidget(self.search_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("clearButton")
        input_layout.addWidget(self.clear_button)

        layout.addLayout(input_layout)

        # Results heading and sorting selector.
        results_header = QHBoxLayout()

        results_heading = QLabel("Results")
        results_heading.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        results_header.addWidget(results_heading)

        results_header.addStretch()

        results_header.addWidget(QLabel("Sort by:"))

        self.sort_selector = QComboBox()
        self.sort_selector.addItem("Word Length", "length")
        self.sort_selector.addItem("Scrabble Score", "score")
        results_header.addWidget(self.sort_selector)

        layout.addLayout(results_header)

        # Favourite controls.
        favorites_layout = QHBoxLayout()

        self.prioritize_favorites = QCheckBox(
            "Prioritize Favourites"
        )
        favorites_layout.addWidget(self.prioritize_favorites)

        favorites_layout.addStretch()

        self.manage_favorites_button = QPushButton(
            "Manage Favourites"
        )
        favorites_layout.addWidget(self.manage_favorites_button)

        layout.addLayout(favorites_layout)

        # Results table.
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(3)
        self.results_table.setHorizontalHeaderLabels(
            ["Word", "Score", "Favourite"]
        )

        self.results_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.results_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.results_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.results_table.setAlternatingRowColors(True)
        self.results_table.verticalHeader().setVisible(False)

        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )

        layout.addWidget(self.results_table)

        # Search statistics.
        self.statistics_label = QLabel(
            "Search statistics will appear here."
        )
        self.statistics_label.setWordWrap(True)
        self.statistics_label.setObjectName("statisticsPanel")

        layout.addWidget(self.statistics_label)

        # Copy selected result.
        self.copy_button = QPushButton("Copy Selected")
        layout.addWidget(self.copy_button)

        self.copy_button.clicked.connect(self._copy_selected_word)

        # Status message.
        self.status_label = QLabel("Enter letters and press Search.")
        layout.addWidget(self.status_label)
        self.status_label.setObjectName("statusLabel")

        # Connect actions.
        self.search_button.clicked.connect(self._on_search)
        self.letter_input.returnPressed.connect(self._on_search)

        self.sort_selector.currentIndexChanged.connect(
            self._refresh_results
        )
        self.prioritize_favorites.toggled.connect(
            self._refresh_results
        )

        self.manage_favorites_button.clicked.connect(
            self._open_favorites_dialog
        )

        self.results_table.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )

        self.results_table.customContextMenuRequested.connect(
            self._show_results_context_menu
        )

        self.clear_button.clicked.connect(self._clear_search)

    
    def _on_search(self):
        """Search for words and calculate search statistics."""

        letters = self.letter_input.text().strip()

        if not letters:
            self._current_results = []
            self._refresh_results()
            self.status_label.setText("Please enter some letters.")
            self.statistics_label.setText(
                "Search statistics will appear here."
            )
            return

        sort_by = self.sort_selector.currentData()

        # Measure how long the solver takes.
        start_time = time.perf_counter()

        try:
            self._current_results = self._solver.find_words(
                letters,
                sort_by=sort_by
            )

        except ValueError as error:
            self._current_results = []
            self._refresh_results()
            self.status_label.setText(str(error))
            self.statistics_label.setText(
                "Search statistics unavailable."
            )
            return

        elapsed_time = time.perf_counter() - start_time

        self._refresh_results()

        result_count = len(self._current_results)

        if result_count == 0:
            self.status_label.setText("No matching words found.")
        else:
            self.status_label.setText(
                f"Found {result_count} matching words."
            )

        self._update_statistics(elapsed_time)


    def _update_statistics(self, elapsed_time: float):
        """Calculate and display statistics for the search results."""

        results = self._current_results

        if not results:
            self.statistics_label.setText(
                f"No matching words found.\n"
                f"Search duration: {elapsed_time:.4f} seconds"
            )
            return

        # Longest matching words.
        longest_length = max(len(word) for word in results)

        longest_words = [
            word for word in results
            if len(word) == longest_length
        ]

        # Highest-scoring matching words.
        scores = {
            word: calculate_score(word)
            for word in results
        }

        highest_score = max(scores.values())

        highest_scoring_words = [
            word for word, score in scores.items()
            if score == highest_score
        ]

        # Average word length.
        average_length = sum(
            len(word) for word in results
        ) / len(results)

        # Format statistics.
        statistics = (
            f"Total matching words: {len(results)}\n"
            f"Longest word(s): {', '.join(longest_words)} "
            f"({longest_length} letters)\n"
            f"Highest-scoring word(s): "
            f"{', '.join(highest_scoring_words)} "
            f"({highest_score} points)\n"
            f"Average word length: {average_length:.2f} letters\n"
            f"Search duration: {elapsed_time:.4f} seconds"
        )

        self.statistics_label.setText(statistics)


    def _refresh_results(self):
        """Refresh the results table using the current display settings."""

        results = list(self._current_results)

        # Keep the existing sort order within each group.
        if self.prioritize_favorites.isChecked():
            favorite_results = [
                word for word in results
                if self._favorites.contains(word)
            ]

            other_results = [
                word for word in results
                if not self._favorites.contains(word)
            ]

            results = favorite_results + other_results

        self.results_table.setRowCount(0)

        for row, word in enumerate(results):
            self.results_table.insertRow(row)

            # Word column.
            word_item = QTableWidgetItem(word)
            word_item.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            self.results_table.setItem(row, 0, word_item)

            # Score column.
            score_item = QTableWidgetItem(
                str(calculate_score(word))
            )
            score_item.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            self.results_table.setItem(row, 1, score_item)

            # Favourite button.
            is_favorite = self._favorites.contains(word)

            favorite_button = QPushButton(
                "★" if is_favorite else "☆"
            )

            favorite_button.setObjectName("favoriteButton")
            favorite_button.setProperty("favorite", is_favorite)

            favorite_button.setToolTip(
                "Remove from favourites"
                if is_favorite
                else "Add to favourites"
            )

            favorite_button.setFixedSize(34, 24)

            favorite_button.clicked.connect(
                lambda checked=False, selected_word=word:
                    self._toggle_favorite(selected_word)
            )

            self.results_table.setCellWidget(
                row, 2, favorite_button
            )

            self.results_table.setRowHeight(row, 34)


    def _toggle_favorite(self, word: str):
        """Add or remove a word from favourites."""

        try:
            if self._favorites.contains(word):
                self._favorites.remove(word)
            else:
                self._favorites.add(word)

        except (ValueError, OSError) as error:
            QMessageBox.warning(
                self,
                "Favorites Error",
                f"Unable to update favourites:\n{error}"
            )
            return

        self._refresh_results()

    def _open_favorites_dialog(self):
        """Open the favourites management dialog."""

        dialog = FavoritesDialog(self._favorites, self)

        dialog.exec()

        # Refresh results in case favourites were changed.
        self._refresh_results()


    def _copy_selected_word(self):
        """Copy the selected result to the clipboard."""

        selected_row = self.results_table.currentRow()

        if selected_row < 0:
            self.status_label.setText("Select a word to copy.")
            return

        word_item = self.results_table.item(selected_row, 0)

        if word_item is None:
            return

        word = word_item.text()

        QApplication.clipboard().setText(word)

        self.status_label.setText(f"Copied {word} to clipboard.")


    def _show_results_context_menu(self, position):
        """Display a context menu for a selected result."""

        index = self.results_table.indexAt(position)

        if not index.isValid():
            return

        self.results_table.selectRow(index.row())

        context_menu = QMenu(self)

        copy_action = context_menu.addAction("Copy Word")
        copy_action.triggered.connect(self._copy_selected_word)

        context_menu.exec(
            self.results_table.viewport().mapToGlobal(position)
        )


    def keyPressEvent(self, event):
        """Handle keyboard shortcuts for the main window."""

        if (
            event.matches(QKeySequence.StandardKey.Copy)
            and self.results_table.hasFocus()
        ):
            self._copy_selected_word()
            return

        super().keyPressEvent(event)

    def _clear_search(self):
        """Clear the current search and reset the interface."""

        self.letter_input.clear()
        self._current_results = []
        self.results_table.setRowCount(0)

        self.status_label.setText(
            "Enter letters and press Search."
        )

        self.letter_input.setFocus()

        self.statistics_label.setText(
            "Search statistics will appear here."
        )


    def _restore_settings(self):
        """Restore previously saved application settings."""

        # Restore window dimensions and position.
        geometry = self._settings.value("window/geometry")

        if geometry is not None:
            self.restoreGeometry(geometry)

        # Restore sorting preference.
        sort_by = self._settings.value(
            "preferences/sort_by",
            "length"
        )

        sort_index = self.sort_selector.findData(sort_by)

        if sort_index >= 0:
            self.sort_selector.setCurrentIndex(sort_index)

        # Restore favourite prioritization.
        prioritize = self._settings.value(
            "preferences/prioritize_favorites",
            False,
            type=bool
        )

        self.prioritize_favorites.setChecked(prioritize)


    def closeEvent(self, event):
        """Save application settings before closing."""

        # Save window dimensions and position.
        self._settings.setValue(
            "window/geometry",
            self.saveGeometry()
        )

        # Save sorting preference.
        self._settings.setValue(
            "preferences/sort_by",
            self.sort_selector.currentData()
        )

        # Save favourite prioritization.
        self._settings.setValue(
            "preferences/prioritize_favorites",
            self.prioritize_favorites.isChecked()
        )

        self._settings.sync()

        event.accept()
