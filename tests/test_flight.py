import random

import christmas

FRAMES_PER_SECOND = 20
TEAM_WIDTH = 70


def make_flight(seed=1):
    return christmas.Flight(random.Random(seed), TEAM_WIDTH)


def updates_until(flight, flying):
    for count in range(1, 5000):
        flight.update()
        if flight.flying == flying:
            return count
    raise AssertionError("flight never changed state")


def fly_across(flight):
    """Wait for the next flight, then return (direction, positions while flying)."""
    if not flight.flying:
        updates_until(flight, True)
    direction, positions = flight.direction, []
    while flight.flying:
        positions.append(flight.x)
        flight.update()
    return direction, positions


def test_first_flight_starts_after_about_three_seconds():
    flight = make_flight()

    assert not flight.flying
    frames = updates_until(flight, True)

    assert 2.5 * FRAMES_PER_SECOND <= frames <= 3.5 * FRAMES_PER_SECOND


def test_flight_ends_only_when_fully_off_screen():
    flight = make_flight()

    for _ in range(2):
        direction, positions = fly_across(flight)
        entry, exit_ = (-TEAM_WIDTH, 159) if direction > 0 else (160, -TEAM_WIDTH + 1)
        assert positions[0] == entry
        assert positions[-1] == exit_
        assert all(b - a == direction for a, b in zip(positions, positions[1:]))


def test_next_gap_is_between_12_and_30_seconds():
    flight = make_flight()
    gaps = []
    for _ in range(30):
        fly_across(flight)
        gaps.append(updates_until(flight, True))

    assert all(12 * FRAMES_PER_SECOND <= gap <= 30 * FRAMES_PER_SECOND for gap in gaps)
    assert len(set(gaps)) > 5


def test_direction_alternates():
    flight = make_flight()

    directions = [fly_across(flight)[0] for _ in range(4)]

    assert directions == [1, -1, 1, -1]


def test_summon_starts_a_flight_at_once():
    flight = make_flight()

    flight.summon()

    assert flight.flying


def test_summon_is_ignored_while_flying():
    flight = make_flight()
    flight.summon()
    for _ in range(20):
        flight.update()
    before = (flight.x, flight.direction)

    flight.summon()

    assert (flight.x, flight.direction) == before
