from src.gui.word_length_slider import WordLengthSlider


def test_slider_starts_with_full_range(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    assert slider.minimumLength() == 2
    assert slider.maximumLength() == 15


def test_slider_can_set_minimum(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setMinimumLength(5)

    assert slider.minimumLength() == 5
    assert slider.maximumLength() == 15


def test_slider_can_set_maximum(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setMaximumLength(10)

    assert slider.minimumLength() == 2
    assert slider.maximumLength() == 10


def test_minimum_cannot_exceed_maximum(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setMaximumLength(10)
    slider.setMinimumLength(12)

    assert slider.minimumLength() == 10
    assert slider.maximumLength() == 10


def test_maximum_cannot_fall_below_minimum(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setMinimumLength(8)
    slider.setMaximumLength(5)

    assert slider.minimumLength() == 8
    assert slider.maximumLength() == 8


def test_minimum_and_maximum_can_be_equal(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setRange(7, 7)

    assert slider.minimumLength() == 7
    assert slider.maximumLength() == 7


def test_set_range_updates_both_values(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setRange(4, 12)

    assert slider.minimumLength() == 4
    assert slider.maximumLength() == 12


def test_range_changed_signal(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    with qtbot.waitSignal(slider.rangeChanged) as signal:
        slider.setRange(5, 10)

    assert signal.args == [5, 10]


def test_values_are_clamped_to_supported_range(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.setRange(1, 20)

    assert slider.minimumLength() == 2
    assert slider.maximumLength() == 15


def test_slider_position_converts_to_value(qtbot):
    slider = WordLengthSlider()
    qtbot.addWidget(slider)

    slider.resize(700, 130)

    start, end = slider._track_bounds()

    assert slider._value_for_position(start) == 2
    assert slider._value_for_position(end) == 15