import christmas
from tests.fake_display import FakeDisplay
from tests.test_sky import logical_pixels_written

LEFT = 20
REINDEER_WIDTH = 14


def draw_team(direction, frame):
    display = FakeDisplay()
    pens = christmas.make_pens(display)
    christmas.Santa().draw(display, pens, LEFT, direction, frame)
    return display, pens


def team_pixels(direction, frame):
    return logical_pixels_written(draw_team(direction, frame)[0])


def red_pixels(direction, frame):
    display, pens = draw_team(direction, frame)
    return {
        (x, y)
        for x, y in logical_pixels_written(display)
        if display.pixel(x * 2, y * 2) == pens["red"]
    }


def test_team_faces_its_direction_of_travel():
    right, left = team_pixels(1, 0), team_pixels(-1, 0)
    mirror = 2 * LEFT + christmas.TEAM_WIDTH - 1

    assert left == {(mirror - x, y) for x, y in right}
    assert left != right
    assert min(x for x, _ in right) >= LEFT
    assert max(x for x, _ in right) == LEFT + christmas.TEAM_WIDTH - 1


def test_reindeer_legs_alternate():
    leader_starts = LEFT + christmas.TEAM_WIDTH - REINDEER_WIDTH
    shapes = set()
    for frame in range(64):
        leader = [(x, y) for x, y in team_pixels(1, frame) if x >= leader_starts]
        top = min(y for _, y in leader)
        shapes.add(frozenset((x, y - top) for x, y in leader))

    assert len(shapes) == 2


def test_team_stays_in_the_sky_band():
    rows = {y for direction in (1, -1) for frame in range(64) for _, y in team_pixels(direction, frame)}

    assert min(rows) >= 4
    assert max(rows) <= 44


def test_leader_has_a_red_nose():
    sleigh_ends = LEFT + 24
    leader_starts = LEFT + christmas.TEAM_WIDTH - REINDEER_WIDTH

    reds = red_pixels(1, 0)

    assert any(x >= leader_starts for x, _ in reds)
    assert not any(sleigh_ends <= x < leader_starts for x, _ in reds)
