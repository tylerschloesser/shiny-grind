# shiny-grind

Automated Pokémon shiny hunting for Nintendo Switch. Emulates a Switch Pro Controller over Bluetooth using [NXBT](https://github.com/Brikwerk/nxbt), captures video frames from a USB capture card via FFmpeg, and compares screenshots against a reference image to detect shiny encounters.

Currently configured for soft-resetting Charmander in a starter encounter, but adaptable to other Pokémon/games.

## Hardware requirements

- Linux machine with Bluetooth (BlueZ)
- USB video capture card (HDMI input)
- Nintendo Switch docked or with HDMI output

## System dependencies

```bash
sudo apt install ffmpeg wmctrl xset
```

NXBT also requires BlueZ and D-Bus (typically pre-installed on Linux).

## Python setup

Python 3.12+ recommended.

```bash
# system-site-packages is needed because NXBT requires system-level Bluetooth/D-Bus access
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install nxbt Pillow
```

## Usage

```bash
sudo python3 cli.py
```

Requires `sudo` because NXBT needs root access to the Bluetooth stack.

On startup the script:
1. Disables screensaver/screen lock (re-enables on exit)
2. Opens a live video feed from the capture card via `ffplay`
3. Connects to the Switch as a Pro Controller over Bluetooth

For the first connection, the Switch must be on the "Change Grip/Order" screen (found in the Controllers menu). Once paired, the MAC address is saved to `switch_mac.txt` and future launches will reconnect automatically without needing that screen.

To view the Switch output before launching `cli.py` (useful for navigating to the Change Grip/Order screen or testing your capture card):

```bash
ffplay -f v4l2 -video_size 1920x1080 -i /dev/video0
```

Once connected, you get an interactive prompt. Use it to navigate to the point in your game where the soft-reset loop should begin — `go` assumes you're already in-game and ready for a soft reset.

- Type button names to press them: `a`, `b`, `x`, `y`, `l`, `r`, `zl`, `zr`, `plus`/`start`, `minus`/`select`, `up`, `down`, `left`, `right`, `home`
- Type multiple buttons separated by spaces for simultaneous presses: `a b`
- Type `go` to start the automated shiny grind loop
- Type `q` to quit

## How it works

The `go` command runs a soft-reset loop:

1. Soft-resets the game (A + B + Start + Select)
2. Plays through the encounter sequence with timed button presses
3. Pauses the video feed and captures a screenshot via FFmpeg
4. Crops the sprite region from the screenshot and compares it pixel-by-pixel against the reference image
5. Based on the match percentage:
   - **>= 98%** — Normal encounter. Saved to `captures/identical/`, loop continues.
   - **60–97%** — Possible shiny candidate. Saved as `shiny_candidate_*.png`, sends a push notification, and stops.
   - **< 60%** — Wrong screen or dropped inputs. Saved to `captures/wrong_screen/`, loop retries.
6. Restarts the video feed and repeats

## Notifications

When a shiny candidate is detected, a push notification with the screenshot is sent via [ntfy.sh](https://ntfy.sh). The topic is set by `NTFY_TOPIC` in `cli.py`.

## Adapting for your own setup

Things you'll need to change in `cli.py`:

| What | Where | Why |
|------|-------|-----|
| `REFERENCE_PATH` / `reference_charmander.png` | Top of file | Replace with a screenshot of the non-shiny Pokémon you're hunting |
| `SPRITE_REGION` bounding box `(210, 220, 935, 620)` | `compare_sprite()` | Adjust to where the sprite appears on screen for your game/encounter |
| `NTFY_TOPIC` | Top of file | Change to your own ntfy.sh topic for notifications |
| Hardcoded paths (`/home/vboxuser/repos/shiny-grind/`) | `MAC_FILE`, `CAPTURE_PATH`, etc. | Update to your own directory |
| Button sequence in `grind_loop()` | The A/B/Start presses and `time.sleep()` delays | Timed for a specific Charmander starter encounter; re-time for different encounters/games |
| `ffplay` window positioning (`wmctrl -e`) | `start_ffplay()` | Depends on your screen resolution |
| Video device (`/dev/video0`) and resolution (`1920x1080`) | `start_ffplay()` and `capture_frame()` | May differ for your capture card |
| Match thresholds (98% / 60%) | `grind_loop()` | May need tuning depending on the Pokémon and capture quality |

## Notes

- Requires `sudo` for NXBT Bluetooth access
- Screensaver/screen lock is disabled during operation and re-enabled on exit
- The Switch MAC address is cached in `switch_mac.txt` for faster reconnection
- Captures are saved to the `captures/` directory
- The attempt counter persists across restarts by counting existing files in `captures/identical/`
- Developed and tested on Linux running in VirtualBox on a Windows host. The Bluetooth adapter and USB capture card need to be passed through to the VM via VirtualBox's USB device filters (Settings > USB)
