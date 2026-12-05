import random

import christmas
from tests.fake_display import FakeDisplay


def make_scene():
    display = FakeDisplay()
    pens = christmas.make_pens(display)
    scene = christmas.Scene(display, memoryview(display), pens, random.Random(1))
    return scene, display, pens


def test_restored_background_matches_a_fresh_landscape_render():
    scene, display, _ = make_scene()
    fresh = FakeDisplay()
    christmas.draw_landscape(fresh, christmas.make_pens(fresh))
    scene.flight.summon()
    for _ in range(100):
        scene.update()
        scene.draw()
    assert scene.flight.flying
    assert display.buffer != fresh.buffer

    scene.restore()

    assert display.buffer == fresh.buffer


def test_snow_draws_in_front_of_santa():
    scene, display, pens = make_scene()
    scene.flight.summon()
    for _ in range(100):
        scene.update()
    scene.draw()
    x, y = next(
        (x, y)
        for y in range(20, 40)
        for x in range(160)
        if display.pixel(x * 2, y * 2) == pens["red"]
    )
    near = scene.snow.flakes[0]
    near[0], near[1] = x * christmas.SUB, y * christmas.SUB

    scene.draw()

    assert display.pixel(x * 2, y * 2) == pens["white"]
