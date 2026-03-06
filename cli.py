#!/usr/bin/env python3
"""Interactive Switch controller. Run with sudo.

Type button names to press them: a, b, x, y, l, r, zl, zr, plus, minus,
up, down, left, right, home

Type multiple buttons separated by space to press simultaneously: a b
Type 'go' to start the shiny grind loop.
Type 'q' to quit.
"""

import nxbt
import os
import time
import subprocess
import shutil
import urllib.request
from PIL import Image

MAC_FILE = "/home/vboxuser/repos/shiny-grind/switch_mac.txt"
REFERENCE_PATH = "/home/vboxuser/repos/shiny-grind/reference_charmander.png"
CAPTURE_PATH = "/home/vboxuser/repos/shiny-grind/current_capture.png"
CAPTURES_DIR = "/home/vboxuser/repos/shiny-grind/captures"
NTFY_TOPIC = "shiny-7jw6ltddno"


def notify_shiny(image_path, match_pct):
    """Send push notification (with screenshot) via ntfy.sh."""
    try:
        with open(image_path, "rb") as f:
            req = urllib.request.Request(
                f"https://ntfy.sh/{NTFY_TOPIC}",
                data=f.read(),
                headers={
                    "Title": f"POSSIBLE SHINY! ({match_pct:.1f}% match)",
                    "Filename": "shiny_candidate.png",
                },
            )
            urllib.request.urlopen(req)
    except Exception as e:
        print(f"Notification failed: {e}")

BUTTON_NAMES = {}  # reverse map for logging

BUTTON_MAP = {
    "a": nxbt.Buttons.A,
    "b": nxbt.Buttons.B,
    "x": nxbt.Buttons.X,
    "y": nxbt.Buttons.Y,
    "l": nxbt.Buttons.L,
    "r": nxbt.Buttons.R,
    "zl": nxbt.Buttons.ZL,
    "zr": nxbt.Buttons.ZR,
    "plus": nxbt.Buttons.PLUS,
    "start": nxbt.Buttons.PLUS,
    "minus": nxbt.Buttons.MINUS,
    "select": nxbt.Buttons.MINUS,
    "up": nxbt.Buttons.DPAD_UP,
    "down": nxbt.Buttons.DPAD_DOWN,
    "left": nxbt.Buttons.DPAD_LEFT,
    "right": nxbt.Buttons.DPAD_RIGHT,
    "home": nxbt.Buttons.HOME,
}

# Build reverse map for logging
for name, btn in BUTTON_MAP.items():
    if btn not in BUTTON_NAMES:
        BUTTON_NAMES[btn] = name


def press(nx, ctrl, buttons):
    names = [BUTTON_NAMES.get(b, "?") for b in buttons]
    print(f"  >> {' + '.join(names)}")
    nx.press_buttons(ctrl, buttons)


def start_ffplay():
    proc = subprocess.Popen(
        ["ffplay", "-f", "v4l2", "-video_size", "1920x1080", "-i", "/dev/video0",
         "-window_title", "Switch"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    # Position window on right half of screen (2560x1334)
    time.sleep(1)
    subprocess.run(
        ["wmctrl", "-r", "Switch", "-e", "0,1280,0,1280,1334"],
        capture_output=True,
    )
    return proc


def stop_ffplay(proc):
    if proc:
        proc.terminate()
        proc.wait()


def capture_frame():
    subprocess.run([
        "ffmpeg", "-y", "-f", "v4l2", "-video_size", "1920x1080",
        "-i", "/dev/video0", "-frames:v", "10", "-update", "1", CAPTURE_PATH,
    ], capture_output=True, timeout=10)


SPRITE_REGION = (210, 220, 935, 620)


def compare_sprite():
    """Compare sprite region only. Returns match percentage (0-100)."""
    ref = Image.open(REFERENCE_PATH).crop(SPRITE_REGION)
    img = Image.open(CAPTURE_PATH).crop(SPRITE_REGION)
    ref_pixels = ref.load()
    img_pixels = img.load()
    w, h = ref.size
    total = w * h
    matching = 0
    for y in range(h):
        for x in range(w):
            r1, g1, b1 = ref_pixels[x, y][:3]
            r2, g2, b2 = img_pixels[x, y][:3]
            if abs(r1 - r2) <= 20 and abs(g1 - g2) <= 20 and abs(b1 - b2) <= 20:
                matching += 1
    return matching / total * 100


def grind_loop(nx, ctrl, ffplay_proc):
    identical_dir = os.path.join(CAPTURES_DIR, "identical")
    wrong_screen_dir = os.path.join(CAPTURES_DIR, "wrong_screen")
    os.makedirs(identical_dir, exist_ok=True)
    os.makedirs(wrong_screen_dir, exist_ok=True)

    # Seed attempt counter from existing captures so restarts continue numbering
    attempt = len([f for f in os.listdir(identical_dir) if f.endswith(".png")])
    try:
        while True:
            attempt += 1
            print(f"\n=== Attempt {attempt} [{time.strftime('%H:%M:%S')}] ===")

            # Soft reset: A + B + Start + Select
            print("Soft resetting...")
            press(nx, ctrl, [nxbt.Buttons.A, nxbt.Buttons.B, nxbt.Buttons.PLUS, nxbt.Buttons.MINUS])
            time.sleep(1)

            # === SEQUENCE STARTS HERE ===
            time.sleep(3)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(0.1)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(0.1)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(3)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(1.5)
            press(nx, ctrl, [nxbt.Buttons.B])
            time.sleep(3)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(2)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(2)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(2)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(5)
            press(nx, ctrl, [nxbt.Buttons.B])
            time.sleep(3)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(4)
            press(nx, ctrl, [nxbt.Buttons.PLUS])
            time.sleep(0.1)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(1)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(0.1)
            press(nx, ctrl, [nxbt.Buttons.A])
            time.sleep(2)
            # === SEQUENCE ENDS HERE ===

            # Stop ffplay, capture, restart ffplay
            print("Checking screenshot...")
            stop_ffplay(ffplay_proc)
            capture_frame()
            ffplay_proc = start_ffplay()

            pct = compare_sprite()
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            print(f"Sprite match: {pct:.1f}%")
            if pct >= 98:
                shutil.copy(CAPTURE_PATH, os.path.join(identical_dir, f"{timestamp}.png"))
                print("Normal Charmander. Resetting...")
            elif pct >= 60:
                save_path = f"/home/vboxuser/repos/shiny-grind/shiny_candidate_{timestamp}.png"
                shutil.copy(CAPTURE_PATH, save_path)
                print(f"POSSIBLE SHINY! ({pct:.1f}% match) Saved to {save_path}")
                notify_shiny(save_path, pct)
                print("Possible shiny found! Stopping.")
                break
            else:
                shutil.copy(CAPTURE_PATH, os.path.join(wrong_screen_dir, f"{timestamp}.png"))
                print("Wrong screen (dropped inputs?). Retrying...")
    except KeyboardInterrupt:
        print(f"\nStopped after {attempt} attempts.")

    return ffplay_proc


def main():
    # Disable screen lock/screensaver so it doesn't kill the connection
    subprocess.run(["xset", "s", "off"], capture_output=True)
    subprocess.run(["xset", "-dpms"], capture_output=True)
    print("Screen lock disabled for this session.")

    print("Starting video feed...")
    ffplay_proc = start_ffplay()
    time.sleep(2)

    nx = nxbt.Nxbt()

    # Try reconnecting to a previously paired Switch
    if os.path.exists(MAC_FILE):
        with open(MAC_FILE) as f:
            mac = f.read().strip()
        print(f"Reconnecting to {mac}...")
        try:
            ctrl = nx.create_controller(nxbt.PRO_CONTROLLER, reconnect_address=mac)
            nx.wait_for_connection(ctrl)
            print("Reconnected!")
        except Exception as e:
            print(f"Reconnect failed ({e}), falling back to normal pairing...")
            print("Go to Change Grip/Order on the Switch.")
            ctrl = nx.create_controller(nxbt.PRO_CONTROLLER)
            nx.wait_for_connection(ctrl)
            print("Connected!")
    else:
        print("No saved Switch MAC. Go to Change Grip/Order on the Switch.")
        ctrl = nx.create_controller(nxbt.PRO_CONTROLLER)
        print("Waiting for connection...")
        nx.wait_for_connection(ctrl)
        print("Connected!")

    # Save the Switch MAC for future reconnections
    try:
        addresses = nx.get_switch_addresses()
        if addresses:
            with open(MAC_FILE, "w") as f:
                f.write(addresses[0])
            print(f"Saved Switch MAC to {MAC_FILE}")
    except Exception:
        pass

    time.sleep(1)

    print("\nButtons: a b x y l r zl zr plus minus up down left right home")
    print("Type 'go' to start grind loop, 'q' to quit.\n")

    try:
        while True:
            cmd = input("> ").strip().lower()
            if not cmd:
                continue
            if cmd == "q":
                break
            if cmd == "go":
                ffplay_proc = grind_loop(nx, ctrl, ffplay_proc)
                print("\nBack to manual mode.")
                continue

            buttons = []
            for part in cmd.split():
                if part in BUTTON_MAP:
                    buttons.append(BUTTON_MAP[part])
                else:
                    print(f"Unknown button: {part}")
            if buttons:
                press(nx, ctrl, buttons)
    finally:
        stop_ffplay(ffplay_proc)
        # Re-enable screen lock/screensaver
        subprocess.run(["xset", "s", "on"], capture_output=True)
        subprocess.run(["xset", "+dpms"], capture_output=True)
        print("Screen lock re-enabled.")


if __name__ == "__main__":
    main()
