
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QMessageBox,
)

from src.storage.favorites import FavoritesStore


class FavoritesDialog(QDialog):
    """Dialog for viewing and managing saved favourite words."""

    def __init__(self, favorites: FavoritesStore, parent=None):
        super().__init__(parent)

        self._favorites = favorites

        self.setWindowTitle("Manage Favorites")
        self.setMinimumSize(350, 400)

        self._setup_ui()
        self._refresh_list()

    def _setup_ui(self):
        """Create the dialog interface."""

        layout = QVBoxLayout()
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        description = QLabel("Your saved favourite words:")
        description.setObjectName("favoritesDialogTitle")
        layout.addWidget(description)

        self.word_list = QListWidget()
        self.word_list.setObjectName("favoritesList")
        layout.addWidget(self.word_list)

        button_layout = QHBoxLayout()

        self.remove_button = QPushButton("Remove Selected")
        self.remove_button.setObjectName("removeFavoriteButton")

        self.clear_button = QPushButton("Clear All")
        self.clear_button.setObjectName("clearAllButton")

        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("closeDialogButton")

        button_layout.addWidget(self.remove_button)
        button_layout.addWidget(self.clear_button)
        button_layout.addWidget(self.close_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

        self.remove_button.clicked.connect(self._remove_selected)
        self.clear_button.clicked.connect(self._clear_all)
        self.close_button.clicked.connect(self.accept)

    def _refresh_list(self):
        """Refresh the displayed favourite words."""

        self.word_list.clear()

        for word in sorted(self._favorites.get_favorites()):
            self.word_list.addItem(word)

    def _remove_selected(self):
        """Remove the currently selected favourite."""

        selected_item = self.word_list.currentItem()

        if selected_item is None:
            return

        word = selected_item.text()

        self._favorites.remove(word)
        self._refresh_list()

    def _clear_all(self):
        """Remove every saved favourite after confirmation."""

        if not self._favorites.get_favorites():
            return

        answer = QMessageBox.question(
            self,
            "Clear Favorites",
            "Are you sure you want to remove all saved favourites?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer == QMessageBox.StandardButton.Yes:
            self._favorites.clear()
            self._refresh_list()
