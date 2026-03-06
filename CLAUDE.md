# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python automation for Pokémon Shiny hunting on Nintendo Switch. Controls a Switch Pro Controller via Bluetooth (NXBT), captures video frames via FFmpeg, and compares screenshots against a reference image to detect shiny Charmander encounters.

## Running

All controller scripts require `sudo` for Bluetooth hardware access:

```bash
sudo python3 controller.py      # Interactive mode (manual buttons + auto-grind)
sudo python3 shiny_grind.py     # Headless automated grind loop
python3 check_shiny.py [image]  # Check if a screenshot contains a shiny (no sudo needed)
```

The virtual environment is at `.venv/`. Key dependencies: `nxbt`, `Pillow`. System dependencies: `ffmpeg`, `ffplay`, `wmctrl`, `xset`.

## Architecture

- **controller.py** — Interactive controller with manual button input and an auto-grind loop. Maps human-readable button names to NXBT enums.
- **shiny_grind.py** — Hands-off grind loop: resets game, captures screenshot, compares against reference, classifies result, repeats.
- **check_shiny.py** — Standalone image comparison utility. Contains `compare_sprite()` which compares the sprite region pixel-by-pixel.
- **test_connection.py** — NXBT Bluetooth connection test.

## Image Comparison Thresholds

Sprite-region-only comparison (bounding box `(210, 220, 935, 620)`) against `reference_charmander.png`. This avoids false positives from nature/gender/ID changes across encounters:
- **100% match** → Normal encounter (saved to `captures/identical/`)
- **50–99% match** → Possible shiny candidate (saved as `shiny_candidate_*.png`, stops grinding)
- **<50% match** → Wrong screen / dropped input (saved to `captures/wrong_screen/`, retries)

## Conventions

- Paths are hardcoded to `/home/vboxuser/repos/shiny-grind/`
- Switch MAC address is cached in `switch_mac.txt` for reconnection
- Button sequences use `time.sleep()` delays for game timing sync
- Scripts disable screen lock/screensaver via `xset` during operation
