import pytest

from tests.fake_display import FakeDisplay


def test_fake_packs_even_x_in_high_nibble():
    display = FakeDisplay()

    display.set_pen(0xA)
    display.rectangle(0, 0, 1, 1)
    display.set_pen(0x3)
    display.rectangle(1, 0, 1, 1)

    assert memoryview(display)[0] == 0xA3
    assert len(memoryview(display)) == 38400


def test_fake_rectangle_clips():
    display = FakeDisplay()

    display.set_pen(5)
    display.rectangle(-3, -3, 5, 5)
    display.rectangle(318, 239, 10, 10)

    assert display.pixel(0, 0) == 5
    assert display.pixel(1, 1) == 5
    assert display.pixel(2, 2) == 0
    assert display.pixel(319, 239) == 5
    assert sum(display.written) == 4 + 2


def test_fake_create_pen_raises_on_the_seventeenth():
    display = FakeDisplay()
    pens = [display.create_pen(i, i, i) for i in range(16)]

    assert pens == list(range(16))
    with pytest.raises(ValueError):
        display.create_pen(1, 2, 3)


def test_fake_records_written_pixels():
    display = FakeDisplay()

    display.set_pen(0)
    display.rectangle(10, 20, 2, 1)

    assert display.written[20 * 320 + 10] == 1
    assert display.written[20 * 320 + 11] == 1
    assert sum(display.written) == 2
