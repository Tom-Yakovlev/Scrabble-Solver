
"""Visual theme and styling for Scrabble Solver."""

COLORS = {
    "charcoal_blue": "#264653",
    "verdigris": "#2a9d8f",
    "jasmine": "#e9c46a",
    "sandy_brown": "#f4a261",
    "burnt_peach": "#e76f51",

    # Supporting neutral colours.
    "background": "#F5F3EC",
    "surface": "#FFFFFF",
    "border": "#D8DFDC",
    "muted_text": "#718187",
}



APP_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #F5F3EC;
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

/* Clear button */

QPushButton#clearButton {
    background-color: #e9c46a;
    color: #264653;
}

QPushButton#clearButton:hover {
    background-color: #f4a261;
}

/* Favourite buttons inside the results table */

QPushButton#favoriteButton {
    min-width: 34px;
    max-width: 34px;
    min-height: 24px;
    max-height: 24px;
    padding: 0px;
    border-radius: 5px;
    font-size: 15pt;
}

QPushButton#favoriteButton[favorite="true"] {
    background-color: #e9c46a;
    color: #264653;
}

QPushButton#favoriteButton[favorite="false"] {
    background-color: #f4a261;
    color: #264653;
}

QPushButton#favoriteButton:hover {
    background-color: #e76f51;
    color: #FFFFFF;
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

QCheckBox::indicator:checked {
    background-color: #2a9d8f;
    border: 1px solid #264653;
}

QCheckBox::indicator:unchecked {
    background-color: #FFFFFF;
    border: 1px solid #718187;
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

QPushButton#removeFavoriteButton {
    background-color: #e9c46a;
    color: #264653;
}

QPushButton#removeFavoriteButton:hover {
    background-color: #f4a261;
    color: #264653;
}

QPushButton#clearAllButton {
    background-color: #e76f51;
    color: #FFFFFF;
}

QPushButton#clearAllButton:hover {
    background-color: #264653;
}

QPushButton#closeDialogButton {
    background-color: #264653;
    color: #FFFFFF;
}

QPushButton#closeDialogButton:hover {
    background-color: #2a9d8f;
}

"""