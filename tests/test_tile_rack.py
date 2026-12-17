from PySide6.QtCore import Qt

from src.gui.tile_rack import TileRack


def test_tile_rack_starts_empty(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    assert rack.text() == ""


def test_tile_rack_accepts_text(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("TOMYAKOVLEV")

    assert rack.text() == "TOMYAKOVLEV"


def test_tile_rack_supports_cursor_position(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("CAT")
    rack.setCursorPosition(1)

    assert rack.cursorPosition() == 1


def test_tile_rack_supports_text_insertion(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("CAT")
    rack.setCursorPosition(1)
    rack.insert("O")

    assert rack.text() == "COAT"


def test_tile_rack_supports_text_deletion(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("COAT")
    rack.setCursorPosition(2)
    rack.backspace()

    assert rack.text() == "CAT"


def test_tile_rack_uses_scrabble_letter_values(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("QUIZ")

    assert rack.text() == "QUIZ"
    assert rack.text()[0] == "Q"



def test_tile_rack_wraps_tiles_into_multiple_rows(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.resize(180, 52)
    rack.setText("ABCDEFGHIJ")

    columns = rack._columns_per_row()
    rows = (len(rack.text()) + columns - 1) // columns

    assert columns > 0
    assert rows > 1
    assert rack.minimumHeight() >= (
        rack.BASE_HEIGHT + (rows - 1) * rack.TILE_PITCH
    )


def test_tile_rack_height_decreases_when_window_widens(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.resize(180, 52)
    rack.setText("ABCDEFGHIJ")
    rack.show()

    qtbot.wait(50)

    narrow_height = rack.minimumHeight()

    rack.resize(500, rack.height())

    qtbot.wait(50)

    wide_height = rack.minimumHeight()

    assert wide_height < narrow_height


def test_tile_rack_mouse_position_selects_nearest_boundary(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.resize(300, 52)
    rack.setText("CAT")

    contents = rack.contentsRect()
    click_x = contents.left() + rack.TILE_PITCH * 2
    click_y = contents.top() + 2

    assert rack._position_from_mouse(click_x, click_y) == 2


def test_tile_rack_mouse_position_accounts_for_wrapped_rows(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.resize(180, 52)
    rack.setText("ABCDEFGHIJ")

    contents = rack.contentsRect()
    columns = rack._columns_per_row()

    click_x = contents.left()
    click_y = contents.top() + 2 + rack.TILE_PITCH

    assert rack._position_from_mouse(click_x, click_y) == columns

def test_tile_rack_set_text_removes_invalid_characters(qtbot):
    rack = TileRack()
    qtbot.addWidget(rack)

    rack.setText("C4A T!")

    assert rack.text() == "CAT"