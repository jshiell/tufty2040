import random

import christmas


def make_snow(seed=1):
    return christmas.Snow(random.Random(seed))


def history(frames):
    """Positions of every flake, frame by frame: a list of (x, y, near) lists."""
    snow = make_snow()
    seen = [snow.positions()]
    for _ in range(frames):
        snow.update()
        seen.append(snow.positions())
    return seen


def fall_over(frames):
    """(distance fallen, near) for the flakes that stay on screen for that many frames."""
    seen = history(frames)
    return [
        (end[1] - start[1], start[2])
        for start, end in zip(seen[0], seen[-1])
        if start[1] < 90
    ]


def test_flakes_fall():
    fallen = fall_over(16)

    assert len(make_snow().positions()) == 80
    assert all(distance > 0 for distance, _ in fallen)


def test_flake_leaving_the_bottom_restarts_at_the_top():
    seen = history(600)

    restarts = [
        after[1]
        for earlier, later in zip(seen, seen[1:])
        for before, after in zip(earlier, later)
        if after[1] < before[1]
    ]

    assert restarts
    assert set(restarts) == {0}
    assert all(0 <= y < 120 for frame in seen for _, y, _ in frame)


def test_flakes_drift_and_wrap_within_the_width():
    seen = history(1200)

    steps = [
        after[0] - before[0]
        for earlier, later in zip(seen, seen[1:])
        for before, after in zip(earlier, later)
        if after[1] >= before[1]
    ]

    assert all(0 <= x < 160 for frame in seen for x, _, _ in frame)
    assert any(step == 1 for step in steps)
    assert any(step == -1 for step in steps)
    assert any(abs(step) == 159 for step in steps)


def test_near_flakes_fall_faster_than_far_ones():
    fallen = fall_over(16)

    near = [distance for distance, is_near in fallen if is_near]
    far = [distance for distance, is_near in fallen if not is_near]

    assert near and far
    assert min(near) > max(far)
