import christmas
from tests.fake_display import FakeDisplay

SKY = ("sky_top", "sky_mid", "sky_low")
SNOW = ("white", "snow_shade")
# Logical area reserved for the moon in the top right of the sky.
MOON_X = range(130, 152)
MOON_Y = range(6, 28)


def render():
    display = FakeDisplay()
    pens = christmas.make_pens(display)
    christmas.draw_landscape(display, pens)
    return display, {pen: name for name, pen in pens.items()}


def colour_at(display, names, x, y):
    """Colour name of logical pixel (x, y)."""
    return names[display.pixel(x * 2, y * 2)]


def test_landscape_paints_every_pixel():
    display, _ = render()

    assert sum(display.written) == 320 * 240


def test_sky_above_snow_below():
    display, names = render()

    assert colour_at(display, names, 0, 0) == "sky_top"
    assert {colour_at(display, names, x, 119) for x in range(160)} <= set(SNOW)


def test_main_tree_has_green_foliage_and_brown_trunk():
    display, names = render()

    assert colour_at(display, names, 104, 49).startswith("pine")
    assert colour_at(display, names, 104, 75).startswith("pine")
    assert colour_at(display, names, 104, 104).startswith("brown")
    foliage = {colour_at(display, names, x, y) for x in range(90, 119) for y in range(70, 98)}
    assert {"pine_dark", "pine_light"} <= foliage


def test_no_scenery_colours_in_the_sky_band():
    display, names = render()

    found = {
        colour_at(display, names, x, y)
        for x in range(160)
        for y in range(4, 45)
        if not (x in MOON_X and y in MOON_Y)
    }

    assert found <= set(SKY)
