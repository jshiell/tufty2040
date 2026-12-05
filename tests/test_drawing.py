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
