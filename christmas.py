"""Looping pixel-art Christmas scene for the Pimoroni Tufty 2040."""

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
TREE_X = 104
# (top y, bottom y, half width) of each tier of the main tree.
TREE_TIERS = ((48, 64, 9), (57, 78, 13), (69, 90, 17), (81, 101, 21))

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


def draw_landscape(display, pens):
    """Draw everything that never moves."""
    draw_sky(display, pens)
    for hill in HILLS:
        draw_hill(display, pens, *hill)
    draw_ground(display, pens)
    for pine in PINES:
        draw_pine(display, pens, *pine)
    draw_main_tree(display, pens)
