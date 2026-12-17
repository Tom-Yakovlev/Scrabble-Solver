from PySide6.QtCore import Qt, Signal, QRectF, QPointF
from PySide6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget, QSizePolicy


class WordLengthSlider(QWidget):
    """A dual-marker slider for selecting minimum and maximum word lengths."""

    MIN_VALUE = 2
    MAX_VALUE = 15

    MINIMUM_HEIGHT = 130

    rangeChanged = Signal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)

        self._minimum_length = self.MIN_VALUE
        self._maximum_length = self.MAX_VALUE
        self._active_marker = None
        self._dark_mode = False

        self.setMinimumHeight(self.MINIMUM_HEIGHT)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

    def set_dark_mode(self, enabled: bool):
        """Update the slider colours for the selected theme."""

        self._dark_mode = enabled
        self.update()
    
    def minimumLength(self) -> int:
        """Return the currently selected minimum word length."""

        return self._minimum_length

    def maximumLength(self) -> int:
        """Return the currently selected maximum word length."""

        return self._maximum_length

    def setMinimumLength(self, value: int):
        """Set the minimum without allowing it to exceed the maximum."""

        value = max(self.MIN_VALUE, min(value, self.MAX_VALUE))
        value = min(value, self._maximum_length)

        if value != self._minimum_length:
            self._minimum_length = value
            self._notify_range_changed()

    def setMaximumLength(self, value: int):
        """Set the maximum without allowing it below the minimum."""

        value = max(self.MIN_VALUE, min(value, self.MAX_VALUE))
        value = max(value, self._minimum_length)

        if value != self._maximum_length:
            self._maximum_length = value
            self._notify_range_changed()

    def setRange(self, minimum: int, maximum: int):
        """Set both values while preserving the minimum/maximum constraint."""

        minimum = max(self.MIN_VALUE, min(minimum, self.MAX_VALUE))
        maximum = max(self.MIN_VALUE, min(maximum, self.MAX_VALUE))

        if minimum > maximum:
            minimum = maximum

        if (
            minimum != self._minimum_length
            or maximum != self._maximum_length
        ):
            self._minimum_length = minimum
            self._maximum_length = maximum
            self._notify_range_changed()

    def _notify_range_changed(self):
        """Notify listeners and repaint the widget."""

        self.rangeChanged.emit(
            self._minimum_length,
            self._maximum_length,
        )
        self.update()

    def _track_bounds(self):
        """Return the horizontal start and end positions of the track."""

        margin = 24

        return margin, max(margin + 1, self.width() - margin)

    def _position_for_value(self, value: int) -> float:
        """Convert a word length into its horizontal pixel position."""

        start, end = self._track_bounds()

        fraction = (
            (value - self.MIN_VALUE)
            / (self.MAX_VALUE - self.MIN_VALUE)
        )

        return start + fraction * (end - start)

    def _value_for_position(self, x: float) -> int:
        """Convert a horizontal pixel position into a word length."""

        start, end = self._track_bounds()

        fraction = (x - start) / (end - start)
        fraction = max(0.0, min(1.0, fraction))

        value = round(
            self.MIN_VALUE
            + fraction * (self.MAX_VALUE - self.MIN_VALUE)
        )

        return max(self.MIN_VALUE, min(value, self.MAX_VALUE))

    def _marker_rect(self, marker: str) -> QRectF:
        """Return the clickable area for a marker."""

        if marker == "minimum":
            x = self._position_for_value(self._minimum_length)
            return QRectF(x - 16, 60, 32, 43)

        x = self._position_for_value(self._maximum_length)
        return QRectF(x - 16, 20, 32, 43)

    def paintEvent(self, event):
        """Draw the track, values, labels, and draggable arrow markers."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        start, end = self._track_bounds()
        track_y = 61

        minimum_x = self._position_for_value(self._minimum_length)
        maximum_x = self._position_for_value(self._maximum_length)

        if self._dark_mode:
            steel_blue = QColor("#669BBC")
            track_grey = QColor("#718D9A")
            text_colour = QColor("#FDF0D5")
        else:
            steel_blue = QColor("#669BBC")
            track_grey = QColor("#C9C2B6")
            text_colour = QColor("#302719")

        # Draw the complete slider track.
        painter.setPen(QPen(track_grey, 5, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap))
        painter.drawLine(
            QPointF(start, track_y),
            QPointF(end, track_y),
        )

        # Highlight the selected range.
        painter.setPen(QPen(steel_blue, 5, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap))
        painter.drawLine(
            QPointF(minimum_x, track_y),
            QPointF(maximum_x, track_y),
        )

        # Draw all available word lengths.
        tick_font = QFont("Arial", 8)
        painter.setFont(tick_font)
        painter.setPen(text_colour)

        for value in range(self.MIN_VALUE, self.MAX_VALUE + 1):
            x = self._position_for_value(value)

            painter.drawLine(
                QPointF(x, track_y - 5),
                QPointF(x, track_y + 5),
            )

            painter.drawText(
                QRectF(x - 12, 67, 24, 16),
                Qt.AlignmentFlag.AlignCenter,
                str(value),
            )

        # Draw the Maximum marker above the track.
        painter.setPen(QPen(steel_blue, 2))
        painter.drawLine(
            QPointF(maximum_x, 26),
            QPointF(maximum_x, 44),
        )

        maximum_arrow = QPolygonF([
            QPointF(maximum_x - 8, 43),
            QPointF(maximum_x + 8, 43),
            QPointF(maximum_x, 61),
        ])

        painter.setBrush(steel_blue)
        painter.drawPolygon(maximum_arrow)

        # Draw the Maximum label.
        painter.setPen(text_colour)
        label_font = QFont("Arial", 9)
        label_font.setBold(True)
        painter.setFont(label_font)

        label_x = max(
            0,
            min(maximum_x - 40, self.width() - 80),
        )

        painter.drawText(
            QRectF(label_x, 2, 80, 18),
            Qt.AlignmentFlag.AlignCenter,
            "Maximum",
        )

        # Draw the Minimum marker below the track.
        painter.setPen(QPen(steel_blue, 2))
        painter.drawLine(
            QPointF(minimum_x, 78),
            QPointF(minimum_x, 96),
        )

        minimum_arrow = QPolygonF([
            QPointF(minimum_x - 8, 79),
            QPointF(minimum_x + 8, 79),
            QPointF(minimum_x, 61),
        ])

        painter.setBrush(steel_blue)
        painter.drawPolygon(minimum_arrow)

        # Draw the Minimum label.
        painter.setPen(text_colour)
        label_x = max(
            0,
            min(minimum_x - 40, self.width() - 80),
        )

        painter.drawText(
            QRectF(label_x, 103, 80, 18),
            Qt.AlignmentFlag.AlignCenter,
            "Minimum",
        )

        painter.end()

    def mousePressEvent(self, event: QMouseEvent):
        """Identify which marker the user wants to drag."""

        if event.button() != Qt.MouseButton.LeftButton:
            return

        position = event.position()

        minimum_hit = self._marker_rect("minimum").contains(position)
        maximum_hit = self._marker_rect("maximum").contains(position)

        if minimum_hit and maximum_hit:
            # If markers overlap horizontally, choose the closer one vertically.
            minimum_distance = abs(position.y() - 82)
            maximum_distance = abs(position.y() - 42)

            self._active_marker = (
                "minimum"
                if minimum_distance < maximum_distance
                else "maximum"
            )

        elif minimum_hit:
            self._active_marker = "minimum"

        elif maximum_hit:
            self._active_marker = "maximum"

        else:
            self._active_marker = None
            return

        self._move_active_marker(position.x())

    def mouseMoveEvent(self, event: QMouseEvent):
        """Move the active marker as the user drags it."""

        if (
            self._active_marker is not None
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            self._move_active_marker(event.position().x())

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Stop dragging when the mouse button is released."""

        if event.button() == Qt.MouseButton.LeftButton:
            self._active_marker = None

    def _move_active_marker(self, x: float):
        """Update the selected marker while respecting the other marker."""

        value = self._value_for_position(x)

        if self._active_marker == "minimum":
            self.setMinimumLength(value)

        elif self._active_marker == "maximum":
            self.setMaximumLength(value)