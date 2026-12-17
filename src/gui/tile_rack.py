from PySide6.QtCore import Qt, QRegularExpression

from PySide6.QtGui import (
    QColor,
    QFont,
    QMouseEvent,
    QPainter,
    QPen,
    QRegularExpressionValidator,
)

from PySide6.QtWidgets import (
    QLineEdit,
    QStyle,
    QStyleOptionFrame,
)

from src.core.scoring import LETTER_VALUES


class TileRack(QLineEdit):
    """A QLineEdit that visually renders entered letters as Scrabble tiles."""

    TILE_SIZE = 38
    TILE_GAP = 4
    TILE_PITCH = TILE_SIZE + TILE_GAP
    BASE_HEIGHT = 52

    def __init__(self, parent=None):
        super().__init__(parent)

        # Restrict input to letters A-Z only.
        self.setValidator(
            QRegularExpressionValidator(
                QRegularExpression("[A-Za-z]*"),
                self,
            )
        )

        self.setPlaceholderText("Enter your letters...")
        self.setMinimumHeight(self.BASE_HEIGHT)

        font = QFont("Consolas", 16)
        self.setFont(font)

        self.setStyleSheet("""
            QLineEdit {
                background-color: #F8F6F0;
                border: 1px solid #A9A39A;
                border-radius: 5px;
                padding: 4px;
                color: transparent;
                selection-background-color: transparent;
            }
        """)

        self._mouse_anchor = None
        self._columns = 1

        self.textChanged.connect(self._update_rack)
        self.cursorPositionChanged.connect(self._update_rack)
        self.selectionChanged.connect(self.update)

    def setText(self, text: str):
        """Set the rack contents, keeping only letters A-Z."""

        filtered_text = "".join(
            character
            for character in text
            if character.isascii() and character.isalpha()
        )

        super().setText(filtered_text)
    
    def _columns_per_row(self):
        """Calculate how many tiles fit across the available width."""

        available_width = self.contentsRect().width()

        return max(
            1,
            (available_width + self.TILE_GAP) // self.TILE_PITCH,
        )

    def _update_rack_height(self):
        """Expand or shrink the rack to fit the required number of rows."""

        columns = self._columns_per_row()
        rows = max(
            1,
            (len(self.text()) + columns - 1) // columns,
        )

        required_height = (
            self.BASE_HEIGHT
            + (rows - 1) * self.TILE_PITCH
        )

        self.setMinimumHeight(required_height)

    def _update_rack(self):
        """Recalculate the layout and repaint the tiles."""

        self._update_rack_height()
        self.update()

    def resizeEvent(self, event):
        """Recalculate the tile layout when the rack changes width."""

        super().resizeEvent(event)

        self._update_rack_height()
        self.update()

    def paintEvent(self, event):
        """Draw the input field and render each character as a tile."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw the native QLineEdit frame.
        option = QStyleOptionFrame()
        self.initStyleOption(option)

        self.style().drawPrimitive(
            QStyle.PrimitiveElement.PE_PanelLineEdit,
            option,
            painter,
            self,
        )

        contents = self.contentsRect()
        columns = self._columns_per_row()

        painter.save()
        painter.setClipRect(contents)

        text = self.text()
        cursor_position = self.cursorPosition()

        selection_start = self.selectionStart()
        selection_length = len(self.selectedText())
        selection_end = selection_start + selection_length

        for index, letter in enumerate(text):
            row = index // columns
            column = index % columns

            tile_x = (
                contents.left()
                + column * self.TILE_PITCH
            )

            tile_y = (
                contents.top()
                + row * self.TILE_PITCH
                + 2
            )

            selected = (
                selection_start >= 0
                and selection_start <= index < selection_end
            )

            # Tile shadow.
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#A69A83"))
            painter.drawRoundedRect(
                tile_x + 2,
                tile_y + 3,
                self.TILE_SIZE,
                self.TILE_SIZE,
                4,
                4,
            )

            # Tile surface.
            painter.setBrush(
                QColor("#D9C39A") if selected else QColor("#E8D4A9")
            )
            painter.setPen(QPen(QColor("#B69B6D"), 1))
            painter.drawRoundedRect(
                tile_x,
                tile_y,
                self.TILE_SIZE,
                self.TILE_SIZE,
                4,
                4,
            )

            # Main letter.
            letter_font = QFont("Arial", 21)
            letter_font.setBold(True)
            painter.setFont(letter_font)
            painter.setPen(QColor("#302719"))

            painter.drawText(
                tile_x,
                tile_y - 1,
                self.TILE_SIZE,
                self.TILE_SIZE,
                Qt.AlignmentFlag.AlignCenter,
                letter.upper(),
            )

            # Scrabble point value.
            score = str(LETTER_VALUES[letter.upper()])

            score_font = QFont("Arial", 8)
            score_font.setBold(True)
            painter.setFont(score_font)

            painter.drawText(
                tile_x + 1,
                tile_y + 17,
                self.TILE_SIZE - 5,
                self.TILE_SIZE - 18,
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignBottom,
                score,
            )

        # Draw the insertion cursor.
        if self.hasFocus() and not self.isReadOnly():
            cursor_row = cursor_position // columns
            cursor_column = cursor_position % columns

            cursor_x = (
                contents.left()
                + cursor_column * self.TILE_PITCH
                - 1
            )

            cursor_y = (
                contents.top()
                + cursor_row * self.TILE_PITCH
                + 2
            )

            painter.setPen(QPen(QColor("#302719"), 1))
            painter.drawLine(
                cursor_x,
                cursor_y,
                cursor_x,
                cursor_y + self.TILE_SIZE,
            )

        # Draw placeholder text when the rack is empty.
        if not text and self.placeholderText():
            painter.setPen(QColor("#888888"))
            painter.setFont(self.font())

            placeholder_rect = contents.adjusted(10, 0, 0, 0)

            painter.drawText(
                placeholder_rect,
                Qt.AlignmentFlag.AlignVCenter
                | Qt.AlignmentFlag.AlignLeft,
                self.placeholderText(),
            )

        painter.restore()

    def _position_from_mouse(self, x, y):
        """Convert a mouse position into a character insertion position."""

        contents = self.contentsRect()
        columns = self._columns_per_row()

        relative_x = x - contents.left()
        relative_y = y - contents.top() - 2

        column = round(relative_x / self.TILE_PITCH)
        row = round(relative_y / self.TILE_PITCH)

        position = row * columns + column

        return max(0, min(position, len(self.text())))

    def mousePressEvent(self, event: QMouseEvent):
        """Position the cursor according to the clicked tile boundary."""

        if event.button() != Qt.MouseButton.LeftButton:
            return

        position = self._position_from_mouse(
            event.position().x(),
            event.position().y(),
        )

        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            if self.hasSelectedText():
                selection_start = self.selectionStart()
                selection_end = (
                    selection_start + len(self.selectedText())
                )

                if self.cursorPosition() == selection_start:
                    self._mouse_anchor = selection_end
                else:
                    self._mouse_anchor = selection_start
            else:
                self._mouse_anchor = self.cursorPosition()

            self.setSelection(
                self._mouse_anchor,
                position - self._mouse_anchor,
            )
        else:
            self._mouse_anchor = position
            self.setCursorPosition(position)
            self.deselect()

        self.setFocus()
        self.update()

    def mouseMoveEvent(self, event: QMouseEvent):
        """Support dragging to select multiple tiles across rows."""

        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self._mouse_anchor is not None
        ):
            position = self._position_from_mouse(
                event.position().x(),
                event.position().y(),
            )

            self.setSelection(
                self._mouse_anchor,
                position - self._mouse_anchor,
            )

            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Finish a mouse selection."""

        if event.button() == Qt.MouseButton.LeftButton:
            self._mouse_anchor = None
            self.update()