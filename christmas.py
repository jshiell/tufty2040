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


def make_pens(display):
    return {name: display.create_pen(*rgb) for name, rgb in PALETTE}


def block(display, x, y):
    """Draw one logical pixel of the 160x120 grid in the current pen."""
    display.rectangle(x * SCALE, y * SCALE, SCALE, SCALE)
