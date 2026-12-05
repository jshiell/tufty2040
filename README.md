# Tufty 2040 Christmas scene

A looping pixel-art winter scene for the [Pimoroni Tufty 2040](https://learn.pimoroni.com/article/getting-started-with-tufty-2040):
a snowy landscape, a Christmas tree with twinkling lights, a cabin with a smoking chimney, the moon
and stars, falling snow, and every so often Santa in his sleigh behind four reindeer.

It is one file, `christmas.py`, drawn on a 160x120 grid of 2x2 pixels in 16 colours.

## Why MicroPython rather than C++

| | MicroPython + PicoGraphics | C++ + pico-sdk |
|---|---|---|
| Drawing and screen update | Same C++ library, called from Python | Native |
| Per-frame logic | Slower | Fastest |
| Setup | Copy a prebuilt `.uf2`, then copy one `.py` | Pico SDK, CMake, ARM toolchain |
| Edit cycle | Copy the file and run | Rebuild and reflash |

**Recommendation: MicroPython.** The scene is small, the drawing is already native code, and there
is no toolchain to install. C++ would be worth it if the frame rate proved too low even with fewer
snowflakes.

## Install

The commands that talk to the board have not yet been tried on one.

1. Flash Pimoroni's MicroPython, if the board does not have it already. Download
   `tufty2040-v1.29.0-2-pimoroni-micropython.uf2` from the
   [pimoroni-pico releases](https://github.com/pimoroni/pimoroni-pico/releases). Hold **BOOT**, tap
   **PWR**, and copy the file to the `RPI-RP2` drive that appears.
2. Try the scene without copying it (stop it with Ctrl-C):

       uvx mpremote run christmas.py

3. Copy it to the board, with Thonny or:

       uvx mpremote cp christmas.py :christmas.py

4. Start it:
   - **With Pimoroni's boot menu**, choose `christmas` from the list.
   - **Without a boot menu** (a freshly flashed board may have none), copy it as `main.py` to start
     it at power-on. This replaces any `main.py` already on the board, so check with
     `uvx mpremote ls` first.

           uvx mpremote cp christmas.py :main.py

## Controls

| Button | Action |
|---|---|
| A | Call Santa (ignored while he is already flying) |
| Up / Down | Brighten or dim the backlight |

Santa first appears after about three seconds, then every 12 to 30 seconds, alternating direction.

While running, the board prints the average time taken per frame over serial every 100 frames. The
target is 50 ms or less. If it is well over, lower `FLAKES` in `christmas.py`.

## Develop on the desktop

Needs [uv](https://docs.astral.sh/uv/). No board required.

    uv run pytest
    uv run python -m tools.preview preview.png --frame 160

The preview renders one frame to a PNG. There are 20 frames to the second; frame 160 has Santa in
the sky.
