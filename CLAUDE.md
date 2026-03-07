# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python automation for Pokémon Shiny hunting on Nintendo Switch. Controls a Switch Pro Controller via Bluetooth (NXBT), captures video frames via FFmpeg, and compares screenshots against a reference image to detect shiny Charmander encounters.

## Running

```bash
sudo python3 cli.py  # Interactive mode (manual buttons) + 'go' for auto-grind loop
```

The virtual environment is at `.venv/`. Key dependencies: `nxbt`, `Pillow`. System dependencies: `ffmpeg`, `ffplay`, `wmctrl`, `xset`.

## Architecture

- **cli.py** — Interactive controller with manual button input and an auto-grind loop. Maps human-readable button names to NXBT enums. Contains `compare_sprite()` for sprite-region pixel comparison.
- **reference_charmander.png** — Reference screenshot of a normal Charmander used for comparison.
- **reference_shiny_charmander.png** — Reference screenshot of a shiny (golden) Charmander for visual comparison.

## Image Comparison Thresholds

Sprite-region-only comparison (bounding box `(210, 220, 935, 620)`) against `reference_charmander.png`. This avoids false positives from nature/gender/ID changes across encounters:
- **>= 98% match** → Normal encounter (saved to `captures/identical/`)
- **60–97% match** → Possible shiny candidate (saved as `shiny_candidate_*.png`, stops grinding)
- **< 60% match** → Wrong screen / dropped input (saved to `captures/wrong_screen/`, retries)

## Conventions

- Paths are hardcoded to `/home/vboxuser/repos/shiny-grind/`
- Switch MAC address is cached in `switch_mac.txt` for reconnection
- Button sequences use `time.sleep()` delays for game timing sync
- Scripts disable screen lock/screensaver via `xset` during operation
