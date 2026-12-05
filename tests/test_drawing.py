import christmas
from tests.fake_display import FakeDisplay


def test_block_fills_a_2x2_square():
    display = FakeDisplay()
    display.set_pen(7)

    christmas.block(display, 3, 4)

    filled = {(x, y) for y in range(240) for x in range(320) if display.pixel(x, y) == 7}
    assert filled == {(6, 8), (7, 8), (6, 9), (7, 9)}
    assert sum(display.written) == 4


def test_palette_creates_every_named_colour_in_order():
    display = FakeDisplay()

    pens = christmas.make_pens(display)

    names = [name for name, _ in christmas.PALETTE]
    assert len(set(names)) == len(names) <= 16
    assert [pens[name] for name in names] == list(range(len(names)))
    assert display.palette == [rgb for _, rgb in christmas.PALETTE]


def test_sprite_runs_merge_adjacent_pixels_and_skip_transparent():
    sprite = ("rr.g", "....", ".www")

    runs = christmas.sprite_runs(sprite)

    assert runs == ((0, 0, 2, "r"), (3, 0, 1, "g"), (1, 2, 3, "w"))


def test_mirrored_sprite_is_flipped():
    runs = christmas.sprite_runs(("rr.g",), mirrored=True)

    assert runs == ((0, 0, 1, "g"), (2, 0, 2, "r"))


def test_sprite_partly_off_screen_draws_visible_part():
    display = FakeDisplay()
    pens = christmas.make_pens(display)

    christmas.draw_sprite(display, pens, christmas.sprite_runs(("rg",)), -1, 0)

    assert [display.pixel(0, 0), display.pixel(1, 1)] == [pens["pine_light"]] * 2
    assert sum(display.written) == 4
