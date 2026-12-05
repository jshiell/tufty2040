import christmas
from tests.fake_display import FakeDisplay
from tests.test_landscape import MOON_X, MOON_Y, colour_at, render


def star_frame(frame):
    display = FakeDisplay()
    christmas.draw_stars(display, christmas.make_pens(display), frame)
    return display


def logical_pixels_written(display):
    return {(i % 320 // 2, i // 320 // 2) for i, written in enumerate(display.written) if written}


def test_moon_is_in_the_landscape():
    display, names = render()

    assert colour_at(display, names, 141, 16) in ("white", "snow_shade")
    assert colour_at(display, names, MOON_X[0], MOON_Y[0]).startswith("sky")


def test_stars_change_between_frames():
    frames = {bytes(star_frame(frame).buffer) for frame in range(0, 80, 8)}

    assert len(frames) > 1


def test_stars_stay_in_the_sky():
    drawn = set()
    for frame in range(0, 400, 4):
        drawn |= logical_pixels_written(star_frame(frame))

    assert len(drawn) >= 20
    assert all(0 <= x < 160 and 0 <= y < 48 for x, y in drawn)
    assert not any(x in MOON_X and y in MOON_Y for x, y in drawn)
