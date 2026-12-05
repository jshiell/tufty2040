import random
import subprocess
import sys
import types
from pathlib import Path

import christmas
from tests.fake_display import FakeDisplay

TICKS_PERIOD = 1 << 30


class FakeClock:
    """MicroPython's millisecond ticks, starting just before they wrap round."""

    def __init__(self):
        self.now = TICKS_PERIOD - 60
        self.sleeps = []

    def advance(self, ms):
        self.now = (self.now + ms) % TICKS_PERIOD

    def ticks_ms(self):
        return self.now

    def ticks_diff(self, end, start):
        half = TICKS_PERIOD // 2
        return (end - start + half) % TICKS_PERIOD - half

    def sleep_ms(self, ms):
        self.sleeps.append(ms)
        self.advance(ms)


class TimedDisplay(FakeDisplay):
    """Each screen update costs a fixed amount of time; backlight changes are kept."""

    def __init__(self, clock, frame_cost):
        super().__init__()
        self.clock = clock
        self.frame_cost = frame_cost
        self.levels = []

    def update(self):
        super().update()
        self.clock.advance(self.frame_cost)

    def set_backlight(self, brightness):
        super().set_backlight(brightness)
        self.levels.append(brightness)


class FakeButton:
    """Reads as pressed on the given loop passes."""

    def __init__(self, pressed=()):
        self.pressed = pressed
        self.reads = 0

    def read(self):
        self.reads += 1
        return self.reads - 1 in self.pressed


def run(frames, frame_cost=20, **pressed):
    clock = FakeClock()
    display = TimedDisplay(clock, frame_cost)
    pens = christmas.make_pens(display)
    scene = christmas.Scene(display, memoryview(display), pens, random.Random(1))
    buttons = {name: FakeButton(pressed.get(name, ())) for name in ("a", "up", "down")}
    reports = []
    christmas.run(scene, display, buttons, clock, frames=frames, report=reports.append)
    return types.SimpleNamespace(scene=scene, display=display, clock=clock, reports=reports)


def test_button_a_summons_santa():
    assert not run(1).scene.flight.flying
    assert run(1, a={0}).scene.flight.flying


def test_backlight_steps_stay_within_3_to_10_tenths():
    result = run(30, up={0, *range(13, 30)}, down=range(1, 13))

    tenths = [10, 9, 8, 7, 6, 5, 4, 3, 4, 5, 6, 7, 8, 9, 10]
    assert result.display.levels == [level / 10 for level in tenths]


def test_loop_sleeps_to_hold_frame_time():
    result = run(5, frame_cost=20)

    assert result.display.updates == 5
    assert result.clock.sleeps == [30] * 5


def test_loop_does_not_sleep_when_a_frame_overruns():
    result = run(5, frame_cost=70)

    assert result.display.updates == 5
    assert result.clock.sleeps == []


def test_loop_reports_average_frame_time_every_100_frames():
    result = run(250, frame_cost=20)

    assert result.reports == ["average frame time: 20.0 ms"] * 2


def test_memory_error_at_startup_prints_a_clear_message(monkeypatch, capsys):
    def no_room(**_):
        raise MemoryError

    picographics = types.SimpleNamespace(PicoGraphics=no_room, DISPLAY_TUFTY_2040=1, PEN_P4=2)
    monkeypatch.setitem(sys.modules, "picographics", picographics)
    monkeypatch.setitem(sys.modules, "pimoroni", types.SimpleNamespace(Button=None))

    christmas.main()

    assert "Not enough memory" in capsys.readouterr().out


def test_importing_on_the_desktop_does_not_start_the_loop():
    result = subprocess.run(
        [sys.executable, "-c", "import christmas"],
        cwd=Path(__file__).parent.parent,
        capture_output=True,
        timeout=20,
    )

    assert result.returncode == 0, result.stderr
