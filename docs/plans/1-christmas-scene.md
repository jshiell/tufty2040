# Plan 1: Looping pixel-art Christmas scene for the Tufty 2040

## Problem

Write a short script for a Pimoroni Tufty 2040 that loops a pixelated winter scene: landscape,
Christmas tree, falling snow, and Santa in a sleigh pulled by reindeer who flies across the sky
every so often. Compare MicroPython with C++ and recommend one.

The project folder was empty apart from this plan: no code, tests, `AGENTS.md`, earlier plans or
git repository.

### MicroPython or C++

Recommendation (accepted): **MicroPython**.

| | MicroPython + PicoGraphics | C++ + pico-sdk |
|---|---|---|
| Drawing and screen update | Same C++ library, called from Python | Native |
| Per-frame logic | Slower | Fastest |
| Setup | Copy a prebuilt `.uf2`, then copy one `.py` | Pico SDK, CMake, ARM toolchain (`cmake` and `arm-none-eabi-gcc` are not installed here) |
| Edit cycle | Copy file and run | Rebuild and reflash |

### Verified facts

Paths are in `pimoroni-pico` at `536ba40` unless marked MicroPython (`v1.29.0`).

- Release `v1.29.0-2` (2026-08-31) ships `tufty2040-v1.29.0-2-pimoroni-micropython.uf2` (GitHub releases API).
- `DISPLAY_TUFTY_2040` is 320x240, parallel bus, default pen RGB332 (`micropython/modules/picographics/picographics.cpp`, `get_display_settings`).
- `PEN_P4` and `DISPLAY_TUFTY_2040` are exported (`picographics.c:149`, `:182`). P4 gives 16 custom colours.
- P4 `create_pen` always takes the next free slot, never matching an existing colour (`libraries/pico_graphics/pico_graphics_pen_p4.cpp:35-46`). From Python it raises `ValueError` when the palette is full (`picographics.cpp`, `ModPicoGraphics_create_pen`, around line 914).
- The P4 framebuffer is `w * h / 2` = 38,400 bytes (`pico_graphics.hpp:467-468`). Even x is stored in the high nibble (`pico_graphics_pen_p4.cpp:58-70`).
- The display exposes that buffer through the buffer protocol (`picographics.c:119`, `ModPicoGraphics_get_framebuffer`). `memoryview` of it is writable, and `fb[:] = copy` restores it (MicroPython `py/objarray.c:246-248`, `:471-542`).
- `PicoGraphics_PenP4` also holds an 8 KB dither cache (`pico_graphics.hpp:446`).
- The rp2 port is built at the "extra features" level (MicroPython `ports/rp2/mpconfigport.h:81`), which enables slice assignment and `random.randint` (`py/mpconfig.h:1627`, `:2070`). `sys.platform` is `"rp2"` (`mpconfigport.h:139`).
- `rectangle` clips to the screen, so off-screen coordinates are safe (`libraries/pico_graphics/pico_graphics.cpp:106-119`).
- `set_backlight` takes 0.0 to 1.0 and raises outside it (`picographics.cpp:783-790`).
- Button pins: A=7, B=8, C=9, UP=22, DOWN=6, with `invert=False` (`micropython/examples/tufty2040/awesome_game.py`). `Button.read()` returns True on press and repeats while held (`micropython/modules_py/pimoroni.py:93-135`).
- Pimoroni's boot menu lists every root `.py` file except `main.py`, and launches the chosen one with `__import__("<file>.py")` (`micropython/examples/tufty2040/main.py`). So the app must be a single file.
- That `__import__` runs `christmas.py` as module `christmas` (so `__name__` is not `"__main__"`). If the module body returned, the import would then raise `ImportError` for `christmas.py` as a submodule (MicroPython `py/builtinimport.c:437-460`). Our loop never returns.
- Flashing: hold BOOT, tap PWR, copy the `.uf2` to the `RPI-RP2` drive (Pimoroni getting-started article).

### Unverified assumptions

- Frame rate: 20 fps is the target. Neither drawing time nor `display.update()` time has been measured; no board is attached here.
- The firmware's free heap, and whether the boot menu's 76,800-byte display buffer is freed before `christmas.py` starts.
- A second `PicoGraphics` works after the menu has built one (Pimoroni's examples do this, but it is untested here).
- `mpy-cross==1.29.0.post2` exists on PyPI, but it has not been run here: neither installation on Python 3.14 nor `python -m mpy_cross`.
- MicroPython dicts may not keep insertion order, so nothing order-dependent is built from a dict.
- A freshly flashed board may not have the boot menu. The README covers both cases.
- `mpremote` commands in the README have not been run against a board.
- Backlight level 0.3 is readable.

## Decisions

- **Language:** MicroPython. Short, no toolchain, drawing is already native code.
- **Pixel size:** 160x120 logical grid, each art pixel a 2x2 block. Pixelated, with room for detail.
- **Testing:** pytest against a fake display, plus a PNG preview on the desktop.
- **Install:** `christmas.py` copied alongside existing files; nothing is overwritten.
- **Buttons:** A calls Santa (ignored while flying); Up/Down change backlight. The level is stored as whole tenths, 3 to 10, starting at 10, so rounding cannot push it out of range.
- **Extras:** twinkling tree lights and star, moon and twinkling stars, snowy cabin with lit windows and chimney smoke. No settling snow (not selected).
- **Single file:** all device code in `christmas.py`, so the boot menu shows one entry. Aim for roughly 350 lines including art.
- **Colour mode:** `PEN_P4`. Half the memory of the default, and exact colours.
- **Palette:** a fixed tuple of at most 16 named colours, all defined in cycle 2, with shared roles (e.g. one red for lights, Santa and the nose). Later cycles reuse them.
- **Rendering:** draw the static landscape once, copy the framebuffer, then each frame restore the copy and draw only moving things.
- **Memory:** `main()` calls `gc.collect()` first, creates the display and background snapshot before sprite runs and other state, and turns a `MemoryError` there into a clear printed message.
- **Frame time:** the loop prints the average frame time over serial every 100 frames, so the device check gives numbers.
- **Art:** sprites are tuples of strings in the source, converted to horizontal runs once at startup. No asset files to upload.
- **Santa:** four reindeer in file, red nose on the leader, two leg frames, gentle bobbing. First flight after about 3 s, then a random 12 to 30 s gap; direction alternates. Flies only in the sky band (logical y 4 to 44), above the tree and smoke (y 48 and below).
- **Snow:** 80 flakes in a slow dim layer and a faster bright layer, drifting gently sideways and wrapping, in integer fixed point to limit garbage collection. Drawn in front of everything.
- **Timing:** speeds are per frame; the loop sleeps to hold 50 ms per frame, using `time.ticks_ms`, `ticks_diff` and `sleep_ms` on the device. A slower board slows the scene rather than skipping.
- **Host testability:** hardware imports live inside `main()`; display, framebuffer, buttons, clock and random source are passed in. `main()` runs only when `sys.platform == "rp2"`.
- **Fake display:** its only pixel storage is a P4-packed 38,400-byte buffer, plus a separate written-pixel mask for tests. pytest `pythonpath` lets tests and the preview tool share it.
- **MicroPython limits:** `christmas.py` imports nothing CPython-only (no `dataclasses`, `typing`, `random.Random`). No `@micropython.native`: try fewer flakes first if frames are slow.
- **Tooling:** `uv` with `pytest` and `mpy-cross` as dev dependencies; the PNG writer uses the standard library only.
- **Repository:** `git init` in the project folder, so each cycle can be committed.

## Cycles (one commit each, suite green at every commit)

Verify gate, recorded in `AGENTS.md` in cycle 1: `uv run pytest`.

1. **Scaffold and fake display.**
   - Red: `test_fake_packs_even_x_in_high_nibble`; `test_fake_rectangle_clips`; `test_fake_create_pen_raises_on_the_seventeenth`; `test_fake_records_written_pixels`.
   - Change: `git init`, `.gitignore`, `pyproject.toml` (with pytest `pythonpath`), `AGENTS.md`, `FakeDisplay` (`rectangle`, `create_pen`, `set_pen`, `clear`, `update`, `set_backlight`, writable framebuffer, written mask).
   - Files: those, `tests/fake_display.py`, `tests/test_fake_display.py`.
2. **Blocks and palette.**
   - Red: `test_block_fills_a_2x2_square` (logical (3, 4) covers screen x 6-7, y 8-9, nothing else); `test_palette_creates_every_named_colour_in_order`.
   - Change: the full palette tuple, `block()`, `make_pens()`.
   - Files: `christmas.py`, `tests/test_drawing.py`.
3. **MicroPython compile check.**
   - Guard: `test_script_cross_compiles` runs `mpy-cross` on `christmas.py`. It catches syntax MicroPython rejects, not missing modules. If the package does not work as assumed, record a deviation and stop to ask.
   - Files: `pyproject.toml`, `tests/test_device_compat.py`.
4. **Sprites.**
   - Red: `test_sprite_runs_merge_adjacent_pixels_and_skip_transparent`; `test_mirrored_sprite_is_flipped`.
   - Guard: `test_sprite_partly_off_screen_draws_visible_part` (the fake already clips).
   - Change: `sprite_runs()`, `draw_sprite()`.
   - Files: `christmas.py`, `tests/test_drawing.py`.
5. **Static landscape.**
   - Red: `test_landscape_paints_every_pixel` (written mask); `test_sky_above_snow_below`; `test_main_tree_has_green_foliage_and_brown_trunk`; `test_no_scenery_colours_in_the_sky_band` (no tree, hill, ground or cabin colours at logical y 4-44; the moon is allowed).
   - Change: `draw_landscape()` with sky bands, hills, snow ground, background pines and the main tree.
   - Files: `christmas.py`, `tests/test_landscape.py`.
6. **PNG preview.**
   - Red: `test_preview_writes_a_320x240_png`.
   - Change: `tools/preview.py` unpacks the fake framebuffer through the palette to PNG. Look at the image and tune the landscape art.
   - Files: `tools/preview.py`, `tests/test_preview.py`.
7. **Moon and twinkling stars.**
   - Red: `test_moon_is_in_the_landscape`; `test_stars_change_between_frames`; `test_stars_stay_in_the_sky`.
   - Files: `christmas.py`, `tests/test_sky.py`.
8. **Tree lights.**
   - Red: `test_lights_sit_on_the_tree`; `test_lights_and_top_star_change_colour_over_time`.
   - Files: `christmas.py`, `tests/test_tree_lights.py`.
9. **Cabin and smoke.**
   - Red: `test_cabin_has_lit_windows`; `test_smoke_rises_from_the_chimney_and_repeats`; `test_smoke_stays_below_the_sky_band`.
   - Files: `christmas.py`, `tests/test_cabin.py`.
10. **Falling snow.**
    - Red (seeded random source): `test_flakes_fall`; `test_flake_leaving_the_bottom_restarts_at_the_top`; `test_flakes_drift_and_wrap_within_the_width`; `test_near_flakes_fall_faster_than_far_ones`.
    - Change: `Snow`.
    - Files: `christmas.py`, `tests/test_snow.py`.
11. **Santa's flight timing.**
    - Red: `test_first_flight_starts_after_about_three_seconds`; `test_flight_ends_only_when_fully_off_screen`; `test_next_gap_is_between_12_and_30_seconds`; `test_direction_alternates`; `test_summon_starts_a_flight_at_once`; `test_summon_is_ignored_while_flying`.
    - Change: `Flight` state machine, counted in frames, taking the team width as a parameter.
    - Files: `christmas.py`, `tests/test_flight.py`.
12. **Santa, sleigh and reindeer art.**
    - Red: `test_team_faces_its_direction_of_travel`; `test_reindeer_legs_alternate`; `test_team_stays_in_the_sky_band`; `test_leader_has_a_red_nose`.
    - Files: `christmas.py`, `tests/test_santa.py`.
13. **Compose the scene.**
    - Red: `test_restored_background_matches_a_fresh_landscape_render` (run frames with Santa flying, restore, compare with `draw_landscape` on a new fake); `test_snow_draws_in_front_of_santa`; `test_preview_includes_santa_when_in_flight`.
    - Change: `Scene` (background snapshot, update, draw order: stars, smoke, lights, Santa, snow); preview renders full frames, with an option to choose the frame.
    - Files: `christmas.py`, `tools/preview.py`, `tests/test_scene.py`, `tests/test_preview.py`.
14. **Main loop and buttons.**
    - Red (fake buttons and clock, bounded frame count): `test_button_a_summons_santa`; `test_backlight_steps_stay_within_3_to_10_tenths`; `test_loop_sleeps_to_hold_frame_time`; `test_loop_does_not_sleep_when_a_frame_overruns`; `test_loop_reports_average_frame_time_every_100_frames`; `test_memory_error_at_startup_prints_a_clear_message`.
    - Guard: `test_importing_on_the_desktop_does_not_start_the_loop` (cannot fail on a desktop; not counted as coverage).
    - Change: `run()`, the tick-safe device clock, and `main()` (`gc.collect()`, P4 display, snapshot, buttons) behind the `rp2` check.
    - Files: `christmas.py`, `tests/test_loop.py`.
15. **README (docs, no test).** MicroPython against C++ summary, flashing, copying with Thonny or `uvx mpremote cp christmas.py :christmas.py`, trying it with `uvx mpremote run christmas.py`, starting from the boot menu, controls, preview and test commands.
    - Files: `README.md`.

### Check on the device (by the user, after cycle 15)

- The scene starts from `mpremote run` and from the boot menu, if present, with no memory error in either case.
- Note the printed frame time. If it is well over 50 ms, reduce the flake count first.
- Nothing is upside down, colours look right, and there is no obvious flicker or tearing.
- A, Up and Down work, and the dimmest backlight level is still readable.
- It runs for 10 minutes without an error.

## Tests touched by user-visible text

None. There were no existing tests.

## Deviations

- `git init` and `.gitignore` landed in the plan commit `c5c96d0` on `main`, not in cycle 1.
- Cycle 1 (`Add project scaffold and fake display`): `AGENTS.md` also has a "Known issue: no shell
  heredocs" section, added at the user's request.
- Cycle 14 (`Add main loop and button controls`, `4c502b1`): no separate device clock was written.
  `main()` passes MicroPython's `time` module to `run()`, which uses only `ticks_ms`, `ticks_diff`
  and `sleep_ms`.
- `christmas.py` is 550 lines at `4c502b1`, against the aim of roughly 350.
