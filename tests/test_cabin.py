import christmas
from tests.fake_display import FakeDisplay
from tests.test_landscape import colour_at, render
from tests.test_sky import logical_pixels_written

CHIMNEY_TOP = 68


def smoke_pixels(frame):
    display = FakeDisplay()
    christmas.draw_smoke(display, christmas.make_pens(display), frame)
    return logical_pixels_written(display)


def test_cabin_has_lit_windows():
    display, names = render()

    assert colour_at(display, names, 21, 88) == "gold"
    assert colour_at(display, names, 38, 88) == "gold"


def test_smoke_rises_from_the_chimney_and_repeats():
    period = christmas.SMOKE_PERIOD

    heights = [christmas.smoke_puffs(frame)[0][1] for frame in range(period)]

    assert CHIMNEY_TOP - 4 <= heights[0] < CHIMNEY_TOP
    assert heights == sorted(heights, reverse=True)
    assert heights[0] - heights[-1] >= 12
    assert christmas.smoke_puffs(period) == christmas.smoke_puffs(0)
    assert smoke_pixels(0) != smoke_pixels(period // 8)


def test_smoke_stays_below_the_sky_band():
    drawn = set()
    for frame in range(christmas.SMOKE_PERIOD):
        drawn |= smoke_pixels(frame)

    assert drawn
    assert all(48 <= y < CHIMNEY_TOP for _, y in drawn)
