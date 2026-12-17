
"""Visual theme and styling for Scrabble Solver."""

COLORS = {
    "charcoal_blue": "#264653",
    "verdigris": "#2a9d8f",
    "jasmine": "#e9c46a",
    "sandy_brown": "#f4a261",
    "burnt_peach": "#e76f51",

    # Supporting neutral colours.
    "background": "#fdf0d5",
    "surface": "#FFFFFF",
    "border": "#D8DFDC",
    "muted_text": "#718187",
}



APP_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #fdf0d5;
}

QWidget {
    color: #264653;
    font-family: "Segoe UI";
    font-size: 10pt;
}

QLabel {
    color: #264653;
}

/* Letter input */

QLineEdit {
    background-color: #FFFFFF;
    color: #264653;
    border: 1px solid #D8DFDC;
    border-radius: 6px;
    padding: 9px;
    selection-background-color: #2a9d8f;
}

QLineEdit:focus {
    border: 2px solid #2a9d8f;
}

/* General buttons */

QPushButton {
    background-color: #2a9d8f;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 9px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #264653;
}

QPushButton:pressed {
    background-color: #1B3943;
}

/* Primary action buttons */

QPushButton#primaryActionButton {
    background-color: #669bbc;
    color: #FFFFFF;
}

QPushButton#primaryActionButton:hover {
    background-color: #527f9d;
}

QPushButton#primaryActionButton:pressed {
    background-color: #3f657f;
}

/* Clear button */

QPushButton#clearButton {
    background-color: #780000;
    color: #FFFFFF;
}

QPushButton#clearButton:hover {
    background-color: #600000;
}

QPushButton#clearButton:pressed {
    background-color: #480000;
}

/* Dropdown */

QComboBox {
    background-color: #FFFFFF;
    color: #264653;
    border: 1px solid #D8DFDC;
    border-radius: 6px;
    padding: 7px;
}

QComboBox:hover {
    border: 1px solid #2a9d8f;
}

/* Checkboxes */

QCheckBox {
    spacing: 8px;
}

/* Results table */

QTableWidget, QListWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F0F4EF;
    color: #264653;
    border: 1px solid #D8DFDC;
    border-radius: 6px;
    gridline-color: #E5EAE7;
    selection-background-color: #2a9d8f;
    selection-color: #FFFFFF;
}

QHeaderView::section {
    background-color: #264653;
    color: #FFFFFF;
    padding: 9px;
    border: none;
    font-weight: bold;
}

QTableWidget::item {
    padding: 6px;
}

/* Statistics panel */

QLabel#statisticsPanel {
    background-color: #e9c46a;
    color: #264653;
    border-radius: 6px;
    padding: 10px;
}

/* Status messages */

QLabel#statusLabel {
    color: #264653;
    padding: 3px;
}

/* Scrollbars */

QScrollBar:vertical {
    background-color: #F5F3EC;
    width: 10px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #2a9d8f;
    border-radius: 4px;
    min-height: 25px;
}

QScrollBar::handle:vertical:hover {
    background-color: #264653;
}

/* Tooltips */

QToolTip {
    background-color: #264653;
    color: #FFFFFF;
    border: 1px solid #e9c46a;
    padding: 5px;
}


/* Favourites dialog */

QLabel#favoritesDialogTitle {
    color: #264653;
    font-size: 16pt;
    font-weight: bold;
    padding-bottom: 6px;
}

QListWidget#favoritesList {
    background-color: #FFFFFF;
    border: 1px solid #D8DFDC;
    border-radius: 6px;
    padding: 5px;
}

QListWidget#favoritesList::item {
    padding: 8px;
    border-bottom: 1px solid #EDF0ED;
}

QListWidget#favoritesList::item:selected {
    background-color: #2a9d8f;
    color: #FFFFFF;
}

/* Remove Selected button */

QPushButton#removeFavoriteButton {
    background-color: #c1121f;
    color: #FFFFFF;
}

QPushButton#removeFavoriteButton:hover {
    background-color: #a00f1a;
}

QPushButton#removeFavoriteButton:pressed {
    background-color: #800c15;
}

/* Clear All button */

QPushButton#clearAllButton {
    background-color: #780000;
    color: #FFFFFF;
}

QPushButton#clearAllButton:hover {
    background-color: #600000;
}

QPushButton#clearAllButton:pressed {
    background-color: #480000;
}

/* Selected word favourite button */

QPushButton#favoriteActionButton {
    background-color: #e9c46a;
    color: #264653;
}

QPushButton#favoriteActionButton:hover {
    background-color: #f4a261;
    color: #264653;
}

QPushButton#favoriteActionButton:disabled {
    background-color: #D8DFDC;
    color: #718187;
}

QPushButton#closeDialogButton {
    background-color: #264653;
    color: #FFFFFF;
}

QPushButton#closeDialogButton:hover {
    background-color: #2a9d8f;
}

"""