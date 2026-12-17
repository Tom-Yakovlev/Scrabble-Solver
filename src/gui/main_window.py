from PySide6.QtGui import QKeySequence
from PySide6.QtCore import Qt, QSettings

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QCheckBox,
    QComboBox,
    QGroupBox,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QMenu,
    QProgressBar,
)

from src.core.solver import ScrabbleSolver
from src.core.scoring import calculate_score
from src.core.sorting import sort_words
from src.storage.favorites import FavoritesStore
from src.gui.favorites_dialog import FavoritesDialog
from src.gui.search_worker import SearchWorker
from src.gui.tile_rack import TileRack
from src.gui.word_length_slider import WordLengthSlider
from src.gui.theme import get_app_stylesheet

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
        self._sort_by = "length"

        # Background search state.
        self._search_worker = None
        self._active_workers = set()
        self._search_start_time = None
        self._search_in_progress = False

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


        # Application header.
        header_layout = QHBoxLayout()

        header_layout.addStretch()

        title = QLabel("SCRABBLE SOLVER")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.theme_button = QPushButton("☀")
        self.theme_button.setObjectName("themeToggleButton")
        self.theme_button.setFixedSize(42, 42)
        self.theme_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.theme_button.setToolTip("Switch to Dark Mode")
        header_layout.addWidget(self.theme_button)
        self.theme_button.clicked.connect(self._toggle_theme)

        layout.addLayout(header_layout)

        # Instructions.
        instructions = QLabel(
            "Enter your available letters to find valid Scrabble words."
        )
        layout.addWidget(instructions)

        # Letter input and search button.
        input_layout = QHBoxLayout()

        # Tile rack for letter input.
        self.letter_input = TileRack()
        input_layout.addWidget(self.letter_input)

        self.search_button = QPushButton("Search")
        self.search_button.setObjectName("primaryActionButton")
        input_layout.addWidget(self.search_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("clearButton")
        input_layout.addWidget(self.clear_button)

        layout.addLayout(input_layout)

        # Search filters.
        filters_group = QGroupBox("Search Filters")
        filters_layout = QVBoxLayout()
        filters_group.setLayout(filters_layout)

        # Word length range selector.
        word_length_label = QLabel("Word Length")
        word_length_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        word_length_label.setStyleSheet("font-weight: bold;")
        filters_layout.addWidget(word_length_label)

        self.word_length_slider = WordLengthSlider()
        filters_layout.addWidget(self.word_length_slider)

        # Prefix and suffix filters.
        pattern_layout = QVBoxLayout()

        # Starts With.
        pattern_layout.addWidget(QLabel("Starts With:"))

        self.prefix_input = TileRack()
        self.prefix_input.setPlaceholderText("Optional prefix")
        pattern_layout.addWidget(self.prefix_input)

        # Ends With.
        pattern_layout.addWidget(QLabel("Ends With:"))

        self.suffix_input = TileRack()
        self.suffix_input.setPlaceholderText("Optional suffix")
        pattern_layout.addWidget(self.suffix_input)

        filters_layout.addLayout(pattern_layout)

        # Required letters filter.
        required_layout = QVBoxLayout()

        required_layout.addWidget(QLabel("Required Letters:"))

        self.required_letters_input = TileRack()
        self.required_letters_input.setPlaceholderText(
            "Optional required letters"
        )
        required_layout.addWidget(self.required_letters_input)

        self.exact_sequence_checkbox = QCheckBox(
            "In this exact order"
        )
        required_layout.addWidget(self.exact_sequence_checkbox)

        filters_layout.addLayout(required_layout)

        layout.addWidget(filters_group)
        layout.addSpacing(12)

        # Results heading.
        results_heading = QLabel("Results")
        results_heading.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(results_heading)

        # Sorting toggle.
        sorting_layout = QHBoxLayout()
        sorting_layout.addWidget(QLabel("Sort by:"))

        self.sort_button_length = QPushButton("Word Length")
        self.sort_button_score = QPushButton("Scrabble Score")

        for button in (self.sort_button_length, self.sort_button_score):
            button.setCheckable(True)
            button.setMinimumWidth(130)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet("""
                QPushButton {
                    background-color: #e0e0e0;
                    color: #555555;
                    border: none;
                    border-radius: 8px;
                    padding: 9px 16px;
                    font-weight: bold;
                }

                QPushButton:checked {
                    background-color: #669bbc;
                    color: white;
                }

                QPushButton:hover:!checked {
                    background-color: #d0d0d0;
                }
            """)
            sorting_layout.addWidget(button)

        self.sort_button_length.clicked.connect(
            lambda: self._set_sort_order("length")
        )
        self.sort_button_score.clicked.connect(
            lambda: self._set_sort_order("score")
        )

        sorting_layout.addStretch()
        layout.addLayout(sorting_layout)

        # Favourite controls.
        favorites_layout = QVBoxLayout()

        self.prioritize_favorites = QCheckBox(
            "Prioritize Favourites"
        )
        favorites_layout.addWidget(self.prioritize_favorites)

        self.manage_favorites_button = QPushButton(
            "Manage Favourites"
        )
        self.manage_favorites_button.setObjectName("primaryActionButton")
        self.manage_favorites_button.setFixedWidth(150)
        favorites_layout.addWidget(self.manage_favorites_button)

        layout.addLayout(favorites_layout)

        # Results table.
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(2)
        self.results_table.setHorizontalHeaderLabels(
            ["Word", "Score"]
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

        layout.addWidget(self.results_table)

        # Search statistics.
        self.statistics_label = QLabel(
            "Search statistics will appear here."
        )
        self.statistics_label.setWordWrap(True)
        self.statistics_label.setObjectName("statisticsPanel")

        layout.addWidget(self.statistics_label)

        # Selected word actions.
        actions_layout = QHBoxLayout()

        self.copy_button = QPushButton("Copy Selected")
        self.copy_button.setObjectName("primaryActionButton")
        actions_layout.addWidget(self.copy_button)

        self.favorite_button = QPushButton("Make Favourite")
        self.favorite_button.setObjectName("favoriteActionButton")
        self.favorite_button.setEnabled(False)
        actions_layout.addWidget(self.favorite_button)

        layout.addLayout(actions_layout)

        self.copy_button.clicked.connect(self._copy_selected_word)

        self.favorite_button.clicked.connect(
            self._toggle_selected_favorite
        )

        self.results_table.itemSelectionChanged.connect(
            self._update_favorite_button
        )

        # Status bar.
        self.statusBar().showMessage("Enter letters and press Search.")

        # Search progress indicator.
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.hide()

        layout.addWidget(self.progress_bar)

        # Connect actions.
        self.search_button.clicked.connect(self._on_search)

        # Launch searches when Enter is pressed in any text input.
        self.letter_input.returnPressed.connect(self._on_search)
        self.prefix_input.returnPressed.connect(self._on_search)
        self.suffix_input.returnPressed.connect(self._on_search)
        self.required_letters_input.returnPressed.connect(self._on_search)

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

    def _apply_theme(self):
        """Apply the currently selected application theme."""

        app = QApplication.instance()

        if self._dark_mode:
            app.setStyleSheet(get_app_stylesheet(True))
            self.theme_button.setText("☾")
            self.theme_button.setToolTip("Switch to Light Mode")
        else:
            app.setStyleSheet(get_app_stylesheet(False))
            self.theme_button.setText("☀")
            self.theme_button.setToolTip("Switch to Dark Mode")
        
        self.word_length_slider.set_dark_mode(self._dark_mode)


    def _toggle_theme(self):
        """Switch between light and dark mode."""

        self._dark_mode = not self._dark_mode
        self._apply_theme()

    def _set_sort_order(self, sort_by):
        """Set the sorting mode and refresh the displayed results."""

        self._sort_by = sort_by

        self.sort_button_length.setChecked(sort_by == "length")
        self.sort_button_score.setChecked(sort_by == "score")

        self._refresh_results()
    

    def _on_search(self):
        """Start a background search for matching words."""

        letters = self.letter_input.text().strip()

        if not letters:
            self.statusBar().showMessage("Please enter some letters.")
            return

        # Request cancellation of any previous search without blocking.
        if self._search_worker is not None:
            self._search_worker.cancel()
            self._search_worker = None

        # Capture the current search settings.
        sort_by = self._sort_by

        min_length = self.word_length_slider.minimumLength()
        max_length = self.word_length_slider.maximumLength()

        search_arguments = {
            "letters": letters,
            "min_length": min_length,
            "max_length": max_length,
            "prefix": self.prefix_input.text().strip(),
            "suffix": self.suffix_input.text().strip(),
            "required_letters": self.required_letters_input.text().strip(),
            "exact_sequence": self.exact_sequence_checkbox.isChecked(),
        }

        # Reset the previous results.
        self._current_results = []
        self._refresh_results()

        # Start measuring the search duration.
        self._search_start_time = time.perf_counter()
        self._search_in_progress = True

        self.statusBar().showMessage("Searching...")
        self.statistics_label.setText("Search in progress...")

        self.progress_bar.show()

        # Create the background worker.
        self._search_worker = SearchWorker(
            solver=self._solver,
            search_arguments=search_arguments,
            sort_by=sort_by,
        )

        # Keep a reference to the worker until its thread finishes.
        worker = self._search_worker
        self._active_workers.add(worker)

        # Connect signals while identifying which worker sent them.
        worker.batch_ready.connect(
            lambda words, worker=worker:
                self._on_batch_ready(worker, words)
        )

        worker.search_completed.connect(
            lambda results, worker=worker:
                self._on_search_completed(worker, results)
        )

        worker.search_cancelled.connect(
            lambda worker=worker:
                self._on_search_cancelled(worker)
        )

        worker.search_failed.connect(
            lambda error, worker=worker:
                self._on_search_failed(worker, error)
        )

        # Release the worker reference after its thread finishes.
        worker.finished.connect(
            lambda worker=worker:
                self._active_workers.discard(worker)
        )
        worker.finished.connect(worker.deleteLater)

        # Start searching.
        worker.start()




    def _on_batch_ready(self, worker, words: list[str]):
        """Receive a batch of matching words from the active worker."""

        if worker is not self._search_worker:
            return

        self._current_results.extend(words)
        self._refresh_results()

        self.statusBar().showMessage(
            f"Searching... {len(self._current_results)} matches found."
        )


    def _on_search_completed(self, worker, results: list[str]):
        """Handle completion of the active background search."""

        if worker is not self._search_worker:
            return

        elapsed_time = time.perf_counter() - self._search_start_time

        self._current_results = results
        self._search_in_progress = False
        self._search_worker = None

        self.progress_bar.hide()
        self._refresh_results()

        result_count = len(results)

        if result_count == 0:
            self.statusBar().showMessage("No matching words found.", 5000)
        else:
            self.statusBar().showMessage("Search complete.", 5000)

        self._update_statistics(elapsed_time)


    def _on_search_cancelled(self, worker):
        """Handle cancellation of the active background search."""

        if worker is not self._search_worker:
            return

        self._search_in_progress = False
        self._search_worker = None
        self.progress_bar.hide()

        self.statusBar().showMessage("Search cancelled.")


    def _on_search_failed(self, worker, error: str):
        """Handle an error from the active background search."""

        if worker is not self._search_worker:
            return

        self._search_in_progress = False
        self._search_worker = None
        self.progress_bar.hide()

        self.statusBar().showMessage(f"Search failed: {error}")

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

        results = sort_words(
            self._current_results,
            self._sort_by
        )

        # Prioritize favourites while preserving the selected sort order.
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

            word_font = word_item.font()
            word_font.setFamily("Arial")
            word_font.setPointSize(11)
            word_font.setBold(True)
            word_item.setFont(word_font)

            self.results_table.setItem(row, 0, word_item)

            # Score column.
            score_item = QTableWidgetItem(
                str(calculate_score(word))
            )
            score_item.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            score_font = score_item.font()
            score_font.setFamily("Arial")
            score_font.setPointSize(11)
            score_font.setBold(True)
            score_item.setFont(score_font)

            self.results_table.setItem(row, 1, score_item)

            self.results_table.setRowHeight(row, 34)

        self._update_favorite_button()


    def _update_favorite_button(self):
        """Update the favourite button based on the selected word."""

        selected_row = self.results_table.currentRow()

        if selected_row < 0:
            self.favorite_button.setText("Make Favourite")
            self.favorite_button.setEnabled(False)
            return

        word_item = self.results_table.item(selected_row, 0)

        if word_item is None:
            self.favorite_button.setEnabled(False)
            return

        word = word_item.text()

        if self._favorites.contains(word):
            self.favorite_button.setText("Remove Favourite")
        else:
            self.favorite_button.setText("Make Favourite")

        self.favorite_button.setEnabled(True)

    def _toggle_selected_favorite(self):
        """Toggle the favourite status of the selected word."""

        selected_row = self.results_table.currentRow()

        if selected_row < 0:
            return

        word_item = self.results_table.item(selected_row, 0)

        if word_item is None:
            return

        word = word_item.text()

        self._toggle_favorite(word)
    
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

        # Restore selection of the word that was just updated.
        for row in range(self.results_table.rowCount()):
            item = self.results_table.item(row, 0)

            if item is not None and item.text() == word:
                self.results_table.selectRow(row)
                break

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
            self.statusBar().showMessage("Select a word to copy.")
            return

        word_item = self.results_table.item(selected_row, 0)

        if word_item is None:
            return

        word = word_item.text()

        QApplication.clipboard().setText(word)

        self.statusBar().showMessage(f"Copied {word} to clipboard.")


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

        # Cancel the active background search, if one exists.
        if self._search_worker is not None:
            self._search_worker.cancel()
            self._search_worker = None

        self._search_in_progress = False
        self.progress_bar.hide()

        self.letter_input.clear()
        self.prefix_input.clear()
        self.suffix_input.clear()
        self.required_letters_input.clear()

        self._current_results = []
        self.results_table.setRowCount(0)
        self._update_favorite_button()

        self.statusBar().showMessage(
            "Enter letters and press Search."
        )

        self.letter_input.setFocus()

        self.statistics_label.setText(
            "Search statistics will appear here."
        )


    def _restore_settings(self):
        """Restore previously saved application settings."""

        # Restore the selected application theme.
        self._dark_mode = self._settings.value(
            "preferences/dark_mode",
            False,
            type=bool
        )

        self._apply_theme()

        # Restore window dimensions and position.
        geometry = self._settings.value("window/geometry")

        if geometry is not None:
            self.restoreGeometry(geometry)

        # Restore sorting preference.
        self._sort_by = self._settings.value(
            "preferences/sort_by",
            "length"
        )

        if self._sort_by not in ("length", "score"):
            self._sort_by = "length"

        self.sort_button_length.setChecked(
            self._sort_by == "length"
        )
        self.sort_button_score.setChecked(
            self._sort_by == "score"
        )

        # Restore favourite prioritization.
        prioritize = self._settings.value(
            "preferences/prioritize_favorites",
            False,
            type=bool
        )

        self.prioritize_favorites.setChecked(prioritize)

        # Restore search filter settings.
        min_length = self._settings.value(
            "filters/min_length",
            2,
            type=int
        )

        max_length = self._settings.value(
            "filters/max_length",
            15,
            type=int
        )

        self.word_length_slider.setRange(min_length, max_length)

        self.prefix_input.setText(
            self._settings.value("filters/prefix", "")
        )

        self.suffix_input.setText(
            self._settings.value("filters/suffix", "")
        )

        self.required_letters_input.setText(
            self._settings.value("filters/required_letters", "")
        )

        exact_sequence = self._settings.value(
            "filters/exact_sequence",
            False,
            type=bool
        )

        self.exact_sequence_checkbox.setChecked(exact_sequence)


    def closeEvent(self, event):
        """Cancel active searches and save application settings before closing."""

        # Cancel all active background searches.
        workers = list(self._active_workers)

        for worker in workers:
            worker.cancel()

        # Wait for all workers to finish before closing the application.
        for worker in workers:
            worker.wait()

        # Clear background search references.
        self._active_workers.clear()
        self._search_worker = None
        self._search_in_progress = False

        # Save window dimensions and position.
        self._settings.setValue(
            "window/geometry",
            self.saveGeometry()
        )

        # Save the selected application theme.
        self._settings.setValue(
            "preferences/dark_mode",
            self._dark_mode
        )

        # Save sorting preference.
        self._settings.setValue(
            "preferences/sort_by",
            self._sort_by
        )

        # Save favourite prioritization.
        self._settings.setValue(
            "preferences/prioritize_favorites",
            self.prioritize_favorites.isChecked()
        )

        # Save search filter settings.
        self._settings.setValue(
            "filters/min_length",
            self.word_length_slider.minimumLength()
        )

        self._settings.setValue(
            "filters/max_length",
            self.word_length_slider.maximumLength()
        )

        self._settings.setValue(
            "filters/prefix",
            self.prefix_input.text()
        )

        self._settings.setValue(
            "filters/suffix",
            self.suffix_input.text()
        )

        self._settings.setValue(
            "filters/required_letters",
            self.required_letters_input.text()
        )

        self._settings.setValue(
            "filters/exact_sequence",
            self.exact_sequence_checkbox.isChecked()
        )

        self._settings.sync()

        event.accept()