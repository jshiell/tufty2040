"""Looping pixel-art Christmas scene for the Pimoroni Tufty 2040.

A summons Santa; Up and Down change the backlight.
"""

import sys

SCALE = 2
WIDTH = 160
HEIGHT = 120

# (top row, rows) of each sky colour.
SKY_BANDS = (("sky_top", 0, 30), ("sky_mid", 30, 24), ("sky_low", 54, 66))
# (centre x, summit y, half width) of each distant hill.
HILLS = ((22, 66, 62), (132, 72, 70), (74, 80, 48))
HILL_BASE = 100
# (centre x, base y, height) of each background pine.
PINES = ((6, 93, 20), (56, 89, 15), (68, 93, 22), (139, 95, 24), (153, 99, 17))
MOON_CENTRE = (141, 16)
MOON_RADIUS = 9
CRATERS = ((137, 13, 3), (143, 19, 4), (144, 11, 2), (136, 20, 2))
# (x, y, phase) of each twinkling star.
STARS = (
    (4, 8, 0), (12, 33, 17), (19, 17, 31), (27, 5, 8), (33, 41, 26), (40, 23, 40),
    (47, 11, 3), (54, 35, 45), (61, 4, 22), (66, 19, 12), (73, 43, 35), (80, 9, 29),
    (86, 28, 6), (93, 15, 43), (99, 38, 19), (107, 6, 38), (113, 22, 1), (119, 45, 24),
    (125, 12, 14), (129, 33, 33), (147, 36, 10), (156, 29, 47), (156, 3, 20), (9, 45, 42),
)
# What a star shows in each step of its twinkle; None leaves the sky bare.
TWINKLE = ("white", "white", "snow_shade", "sparkle", "white", None)
TREE_X = 104
# (top y, bottom y, half width) of each tier of the main tree.
TREE_TIERS = ((48, 64, 9), (57, 78, 13), (69, 90, 17), (81, 101, 21))
CHIMNEY_X = 40
CHIMNEY_TOP = 68
SMOKE_PERIOD = 80
SMOKE_PUFFS = 4
SMOKE_RISE = 17
WINDOWS = ((19, 86), (36, 86))
FLAKES = 80
NEAR_FLAKES = 32
# Flake positions and speeds are integers in sixteenths of a logical pixel.
SUB = 16
FAR_FALL = (4, 6)
NEAR_FALL = (10, 14)
DRIFT = 3
FRAME_MS = 50
FPS = 1000 // FRAME_MS
# Santa's timetable, in frames.
FIRST_FLIGHT = 3 * FPS
SHORTEST_GAP = 12 * FPS
LONGEST_GAP = 30 * FPS
# Backlight levels are whole tenths, so repeated steps cannot drift out of range.
DIMMEST = 3
BRIGHTEST = 10
REPORT_EVERY = 100
BUTTON_PINS = {"a": 7, "up": 22, "down": 6}
LIGHTS = (
    (103, 55), (100, 61), (107, 62), (103, 68), (97, 73), (110, 71), (104, 77), (98, 83),
    (112, 85), (92, 85), (106, 92), (96, 95), (115, 96), (103, 98), (89, 98), (119, 98),
)
LIGHT_COLOURS = ("red", "gold", "blue", "white")

# Sprites face right.
SLEIGH = (
    "........................",
    "...........ww...........",
    "..........wrr...........",
    ".........rrrrr..........",
    ".........wwwww..........",
    "....bb...ffkf...........",
    "...bbbb..wwwww..........",
    "..bbBbbbrrwwwr..........",
    "yy.bbbbrrrrwrrff....yy..",
    "yrrrrrrrrrrrrrrrrrrrry..",
    ".yrrrrrrrrrrrrrrrrrry...",
    "..yyyyyyyyyyyyyyyyyy....",
    "....y..........y........",
    "..yyyyyyyyyyyyyyyyyyyyy.",
)
REINDEER = (
    "..........f.f.",
    "..........fff.",
    "...........f..",
    "..........bbb.",
    "..........bkbb",
    "w........bbb..",
    ".bbbbbbbbbb...",
    "..bbbbbbbbb...",
    "..bbbbbbbbb...",
)
# The nose, as (row, text) replacing the plain head row of the leader.
LEADER_NOSE = (4, "..........bkrr")
LEGS = (
    ("..b.b...b.b...", ".b...b.b...b.."),
    ("...bb....bb...", "...bb....bb..."),
)
REINDEER_AT = (27, 41, 55, 69)
REINDEER_DROP = 3
TEAM_WIDTH = REINDEER_AT[-1] + len(REINDEER[0])
TEAM_Y = 20
BOB = (0, 1, 2, 1)

# Sixteen colours at most: the display runs in 4-bit palette mode.
PALETTE = (
    ("black", (10, 10, 20)),
    ("sky_top", (10, 16, 44)),
    ("sky_mid", (20, 32, 72)),
    ("sky_low", (38, 56, 104)),
    ("hill", (108, 130, 178)),
    ("white", (246, 250, 255)),
    ("snow_shade", (178, 200, 232)),
    ("pine_dark", (14, 64, 50)),
    ("pine_light", (36, 120, 72)),
    ("brown", (146, 94, 52)),
    ("brown_dark", (84, 50, 34)),
    ("red", (216, 40, 46)),
    ("gold", (255, 204, 68)),
    ("blue", (88, 170, 255)),
    ("grey", (146, 148, 166)),
    ("skin", (240, 184, 148)),
)


# Characters used in sprite art, mapped to palette names.
KEYS = {
    "k": "black",
    "h": "hill",
    "w": "white",
    "s": "snow_shade",
    "G": "pine_dark",
    "g": "pine_light",
    "b": "brown",
    "B": "brown_dark",
    "r": "red",
    "y": "gold",
    "c": "blue",
    "e": "grey",
    "f": "skin",
}


def make_pens(display):
    return {name: display.create_pen(*rgb) for name, rgb in PALETTE}


def block(display, x, y, width=1, height=1):
    """Draw logical pixels of the 160x120 grid in the current pen."""
    display.rectangle(x * SCALE, y * SCALE, width * SCALE, height * SCALE)


def sprite_runs(sprite, mirrored=False):
    """Turn rows of colour keys into (x, y, length, key) runs; "." is transparent."""
    runs = []
    for y, row in enumerate(sprite):
        if mirrored:
            row = "".join(reversed(row))
        start = 0
        for x in range(1, len(row) + 1):
            if x == len(row) or row[x] != row[start]:
                if row[start] != ".":
                    runs.append((start, y, x - start, row[start]))
                start = x
    return tuple(runs)


def draw_sprite(display, pens, runs, x, y):
    for run_x, run_y, length, key in runs:
        display.set_pen(pens[KEYS[key]])
        block(display, x + run_x, y + run_y, length)


def pen(display, pens, name):
    display.set_pen(pens[name])


def draw_sky(display, pens):
    for name, top, rows in SKY_BANDS:
        pen(display, pens, name)
        block(display, 0, top, WIDTH, rows)
    # Chequered rows soften the edge between bands.
    for (upper, _, _), (lower, edge, _) in zip(SKY_BANDS, SKY_BANDS[1:]):
        for x in range(0, WIDTH, 2):
            pen(display, pens, lower)
            block(display, x, edge - 1)
            pen(display, pens, upper)
            block(display, x + 1, edge)


def draw_moon(display, pens):
    centre_x, centre_y = MOON_CENTRE
    pen(display, pens, "white")
    for dy in range(-MOON_RADIUS, MOON_RADIUS + 1):
        half = 0
        while (half + 1) ** 2 + dy * dy <= MOON_RADIUS * (MOON_RADIUS + 1):
            half += 1
        block(display, centre_x - half, centre_y + dy, 2 * half + 1)
    pen(display, pens, "snow_shade")
    for x, y, size in CRATERS:
        block(display, x, y, size, size - 1)


def draw_stars(display, pens, frame):
    for x, y, phase in STARS:
        look = TWINKLE[(frame + phase) // 8 % len(TWINKLE)]
        if look == "sparkle":
            pen(display, pens, "gold")
            block(display, x - 1, y, 3)
            block(display, x, y - 1, 1, 3)
        elif look:
            pen(display, pens, look)
            block(display, x, y)


def draw_hill(display, pens, centre, summit, half_width):
    for x in range(max(centre - half_width, 0), min(centre + half_width, WIDTH)):
        top = summit + (HILL_BASE - summit) * (x - centre) ** 2 // half_width**2
        pen(display, pens, "hill")
        block(display, x, top, 1, HILL_BASE - top)
        pen(display, pens, "snow_shade")
        block(display, x, top, 1, 2 if abs(x - centre) < half_width // 4 else 1)


def ground_top(x):
    return 88 + (x - 56) ** 2 // 1000


def draw_ground(display, pens):
    for x in range(WIDTH):
        top = ground_top(x)
        pen(display, pens, "white")
        block(display, x, top, 1, HEIGHT - top)
        pen(display, pens, "snow_shade")
        block(display, x, top, 1, 1)
    # Drifts in the foreground.
    for x, y, length in ((4, 112, 24), (40, 105, 18), (68, 115, 30), (124, 108, 26)):
        block(display, x, y, length)
        block(display, x + 4, y + 1, length - 8)


def draw_pine(display, pens, x, base, height):
    pen(display, pens, "brown_dark")
    block(display, x, base - 2, 1, 3)
    pen(display, pens, "pine_dark")
    for row in range(height - 2):
        half = row // 3 + row % 3
        block(display, x - half, base - height + row, 2 * half + 1)


def draw_main_tree(display, pens):
    pen(display, pens, "snow_shade")
    block(display, TREE_X - 14, 108, 31, 2)
    pen(display, pens, "brown")
    block(display, TREE_X - 3, 99, 7, 10)
    pen(display, pens, "brown_dark")
    block(display, TREE_X + 1, 99, 3, 10)
    for top, bottom, widest in TREE_TIERS:
        for y in range(top, bottom):
            half = widest * (y - top) // (bottom - top - 1)
            pen(display, pens, "pine_light")
            block(display, TREE_X - half, y, 2 * half + 1)
            pen(display, pens, "pine_dark")
            block(display, TREE_X + 1, y, half)
        block(display, TREE_X - widest + 2, bottom - 1, 2 * widest - 3)
        # Snow resting on the tips of the branches.
        pen(display, pens, "white")
        block(display, TREE_X - widest, bottom - 1, 3)
        block(display, TREE_X + widest - 2, bottom - 1, 3)


def draw_tree_lights(display, pens, frame):
    step = frame // 10
    for index, (x, y) in enumerate(LIGHTS):
        pen(display, pens, LIGHT_COLOURS[(step + index) % len(LIGHT_COLOURS)])
        block(display, x, y, 2, 2)
    draw_top_star(display, pens, frame)


def draw_top_star(display, pens, frame):
    bright = frame // 6 % 2
    top = TREE_TIERS[0][0]
    pen(display, pens, "gold")
    block(display, TREE_X - 2, top, 5)
    block(display, TREE_X, top - 2, 1, 5)
    block(display, TREE_X - 1, top - 1, 3, 3)
    if bright:
        pen(display, pens, "white")
        block(display, TREE_X, top)


def draw_cabin(display, pens):
    # Log walls.
    pen(display, pens, "brown")
    block(display, 15, 82, 32, 19)
    pen(display, pens, "brown_dark")
    for y in range(85, 101, 4):
        block(display, 15, y, 32)
    # Snow-covered roof, then the chimney that pokes through it.
    for row in range(13):
        half = 3 + row * 16 // 12
        pen(display, pens, "white")
        block(display, 31 - half, 70 + row, 2 * half)
        pen(display, pens, "snow_shade")
        block(display, 31, 70 + row, half)
    pen(display, pens, "brown_dark")
    block(display, 11, 83, 40)
    pen(display, pens, "red")
    block(display, CHIMNEY_X - 2, CHIMNEY_TOP, 5, 9)
    pen(display, pens, "white")
    block(display, CHIMNEY_X - 3, CHIMNEY_TOP, 7, 2)
    for x, y in WINDOWS:
        pen(display, pens, "brown_dark")
        block(display, x - 1, y - 1, 9, 9)
        pen(display, pens, "gold")
        block(display, x, y, 7, 7)
        pen(display, pens, "brown_dark")
        block(display, x + 3, y, 1, 7)
        block(display, x, y + 3, 7)
    # Door.
    pen(display, pens, "red")
    block(display, 28, 88, 6, 13)
    pen(display, pens, "gold")
    block(display, 32, 94)
    # Snow banked against the walls.
    pen(display, pens, "white")
    block(display, 12, 100, 15, 2)
    block(display, 35, 100, 15, 2)


def smoke_puffs(frame):
    """(x, y, size, age) of each puff drifting up from the chimney."""
    puffs = []
    for index in range(SMOKE_PUFFS):
        age = (frame + index * SMOKE_PERIOD // SMOKE_PUFFS) % SMOKE_PERIOD
        y = CHIMNEY_TOP - 3 - age * SMOKE_RISE // SMOKE_PERIOD
        x = CHIMNEY_X - 1 + age // 9 + age // 7 % 2
        size = 2 + age * 3 // SMOKE_PERIOD
        puffs.append((x, y, size, age))
    return puffs


def draw_smoke(display, pens, frame):
    for x, y, size, age in smoke_puffs(frame):
        pen(display, pens, "grey" if age < SMOKE_PERIOD // 2 else "hill")
        block(display, x + 1, y, size - 1, size)
        block(display, x, y + 1, size + 1, size - 2)


def draw_landscape(display, pens):
    """Draw everything that never moves."""
    draw_sky(display, pens)
    draw_moon(display, pens)
    for hill in HILLS:
        draw_hill(display, pens, *hill)
    draw_ground(display, pens)
    for pine in PINES:
        draw_pine(display, pens, *pine)
    draw_cabin(display, pens)
    draw_main_tree(display, pens)


class Snow:
    """A slow far layer of flakes and a faster near one."""

    def __init__(self, random):
        self.random = random
        self.flakes = [
            self._flake(index < NEAR_FLAKES, random.randint(0, HEIGHT * SUB - 1))
            for index in range(FLAKES)
        ]

    def _flake(self, near, y):
        # [x, y, drift, fall speed, near]
        speed = self.random.randint(*(NEAR_FALL if near else FAR_FALL))
        x = self.random.randint(0, WIDTH * SUB - 1)
        return [x, y, self.random.randint(-DRIFT, DRIFT), speed, near]

    def update(self):
        for flake in self.flakes:
            flake[1] += flake[3]
            if flake[1] >= HEIGHT * SUB:
                flake[:] = self._flake(flake[4], 0)
            else:
                flake[0] = (flake[0] + flake[2]) % (WIDTH * SUB)

    def positions(self):
        return [(flake[0] // SUB, flake[1] // SUB, flake[4]) for flake in self.flakes]

    def draw(self, display, pens):
        for near, name in ((False, "snow_shade"), (True, "white")):
            pen(display, pens, name)
            for flake in self.flakes:
                if flake[4] == near:
                    block(display, flake[0] // SUB, flake[1] // SUB)


class Flight:
    """Decides when Santa is in the sky, where, and heading which way."""

    def __init__(self, random, team_width):
        self.random = random
        self.team_width = team_width
        self.flying = False
        self.direction = 1
        self.x = -team_width
        self.wait = FIRST_FLIGHT

    def summon(self):
        if not self.flying:
            self.flying = True
            self.x = -self.team_width if self.direction > 0 else WIDTH

    def update(self):
        if self.flying:
            self.x += self.direction
            if not -self.team_width < self.x < WIDTH:
                self._land()
        else:
            self.wait -= 1
            if self.wait <= 0:
                self.summon()

    def _land(self):
        self.flying = False
        self.direction = -self.direction
        self.wait = self.random.randint(SHORTEST_GAP, LONGEST_GAP)


class Santa:
    """The sleigh and four reindeer, with sprites prepared for both directions."""

    def __init__(self):
        row, nose = LEADER_NOSE
        leader = REINDEER[:row] + (nose,) + REINDEER[row + 1 :]
        self.sleigh = self._facings(SLEIGH)
        self.reindeer = [
            [self._facings(body + legs) for legs in LEGS]
            for body in (REINDEER, REINDEER, REINDEER, leader)
        ]

    @staticmethod
    def _facings(sprite):
        return {1: sprite_runs(sprite), -1: sprite_runs(sprite, mirrored=True)}

    def draw(self, display, pens, x, direction, frame):
        """Draw the team with its left edge at x, heading right (1) or left (-1)."""

        def left_of(offset, width):
            return x + (offset if direction > 0 else TEAM_WIDTH - offset - width)

        traces = REINDEER_AT[-1] - 21
        pen(display, pens, "gold")
        block(display, left_of(21, traces), TEAM_Y + 10, traces)
        bob = BOB[frame // 8 % len(BOB)]
        draw_sprite(
            display, pens, self.sleigh[direction], left_of(0, len(SLEIGH[0])), TEAM_Y + bob
        )
        for index, (offset, poses) in enumerate(zip(REINDEER_AT, self.reindeer)):
            runs = poses[(frame // 4 + index) % len(LEGS)][direction]
            bob = BOB[(frame // 8 + index + 1) % len(BOB)]
            left = left_of(offset, len(REINDEER[0]))
            draw_sprite(display, pens, runs, left, TEAM_Y + REINDEER_DROP + bob)


class Scene:
    """The still landscape plus everything that moves over it."""

    def __init__(self, display, framebuffer, pens, random):
        self.display = display
        self.framebuffer = framebuffer
        self.pens = pens
        # The snapshot is the biggest allocation, so it is made before anything else.
        draw_landscape(display, pens)
        self.background = bytearray(framebuffer)
        self.santa = Santa()
        self.snow = Snow(random)
        self.flight = Flight(random, TEAM_WIDTH)
        self.frame = 0

    def update(self):
        self.frame += 1
        self.snow.update()
        self.flight.update()

    def restore(self):
        self.framebuffer[:] = self.background

    def draw(self):
        display, pens = self.display, self.pens
        self.restore()
        draw_stars(display, pens, self.frame)
        draw_smoke(display, pens, self.frame)
        draw_tree_lights(display, pens, self.frame)
        if self.flight.flying:
            self.santa.draw(display, pens, self.flight.x, self.flight.direction, self.frame)
        self.snow.draw(display, pens)


def run(scene, display, buttons, clock, frames=None, report=print):
    """Animate the scene, for ever unless a number of frames is given.

    clock provides MicroPython's ticks_ms, ticks_diff and sleep_ms.
    """
    level = BRIGHTEST
    display.set_backlight(level / 10)
    count = spent = 0
    while frames is None or count < frames:
        start = clock.ticks_ms()
        if buttons["a"].read():
            scene.flight.summon()
        step = buttons["up"].read() - buttons["down"].read()
        wanted = min(max(level + step, DIMMEST), BRIGHTEST)
        if wanted != level:
            level = wanted
            display.set_backlight(level / 10)
        scene.update()
        scene.draw()
        display.update()
        elapsed = clock.ticks_diff(clock.ticks_ms(), start)
        count += 1
        spent += elapsed
        if count % REPORT_EVERY == 0:
            report("average frame time: %.1f ms" % (spent / REPORT_EVERY))
            spent = 0
        if elapsed < FRAME_MS:
            clock.sleep_ms(FRAME_MS - elapsed)


def main():
    import gc
    import random
    import time

    from picographics import DISPLAY_TUFTY_2040, PEN_P4, PicoGraphics
    from pimoroni import Button

    gc.collect()
    try:
        display = PicoGraphics(display=DISPLAY_TUFTY_2040, pen_type=PEN_P4)
        scene = Scene(display, memoryview(display), make_pens(display), random)
    except MemoryError:
        print("Not enough memory to start the Christmas scene. Reset the board and try again.")
        return
    buttons = {name: Button(pin, invert=False) for name, pin in BUTTON_PINS.items()}
    run(scene, display, buttons, time)


# True on the board, both under mpremote and when the boot menu imports this file.
if sys.platform == "rp2":
    main()
