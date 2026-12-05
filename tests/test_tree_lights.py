import christmas
from tests.fake_display import FakeDisplay
from tests.test_landscape import colour_at, render
from tests.test_sky import logical_pixels_written

STAR_CENTRE = (104, 48)


def lights_frame(frame):
    display = FakeDisplay()
    pens = christmas.make_pens(display)
    christmas.draw_tree_lights(display, pens, frame)
    return display, {pen: name for name, pen in pens.items()}


def near_star(x, y):
    return abs(x - STAR_CENTRE[0]) <= 2 and abs(y - STAR_CENTRE[1]) <= 3


def test_lights_sit_on_the_tree():
    tree, tree_names = render()
    lights = {p for p in logical_pixels_written(lights_frame(0)[0]) if not near_star(*p)}

    assert len(lights) >= 30
    under = {colour_at(tree, tree_names, x, y) for x, y in lights}
    assert under <= {"pine_light", "pine_dark", "white"}


def test_lights_and_top_star_change_colour_over_time():
    light = sorted(p for p in logical_pixels_written(lights_frame(0)[0]) if not near_star(*p))[0]
    frames = [lights_frame(frame) for frame in range(0, 80, 2)]

    light_colours = {colour_at(display, names, *light) for display, names in frames}
    star_colours = {colour_at(display, names, *STAR_CENTRE) for display, names in frames}

    assert len(light_colours) >= 3
    assert len(star_colours) >= 2
    assert star_colours <= {"gold", "white"}
