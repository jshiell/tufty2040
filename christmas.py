"""Looping pixel-art Christmas scene for the Pimoroni Tufty 2040."""

SCALE = 2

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
