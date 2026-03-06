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
from PIL import Image

MAC_FILE = "/home/vboxuser/repos/shiny-grind/switch_mac.txt"
REFERENCE_PATH = "/home/vboxuser/repos/shiny-grind/reference_charmander.png"
CAPTURE_PATH = "/home/vboxuser/repos/shiny-grind/current_capture.png"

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


def compare_screenshot():
    """Compare full screenshots. Returns (identical, pixel_match_ratio)."""
    ref = Image.open(REFERENCE_PATH)
    img = Image.open(CAPTURE_PATH)
    ref_pixels = list(ref.getdata())
    img_pixels = list(img.getdata())
    total = len(ref_pixels)
    matching = sum(1 for a, b in zip(ref_pixels, img_pixels) if a == b)
    return ref_pixels == img_pixels, matching / total


def grind_loop(nx, ctrl, ffplay_proc):
    attempt = 0
    try:
        while True:
            attempt += 1
            print(f"\n=== Attempt {attempt} ===")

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

            identical, ratio = compare_screenshot()
            print(f"Pixel match: {ratio:.1%}")
            if identical:
                print("Normal Charmander. Resetting...")
            elif ratio >= 0.5:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                save_path = f"/home/vboxuser/repos/shiny-grind/shiny_candidate_{timestamp}.png"
                shutil.copy(CAPTURE_PATH, save_path)
                print(f"DIFFERENT! Saved to {save_path}")
                print("Possible shiny found! Stopping.")
                break
            else:
                print("Too different — likely wrong screen (dropped inputs?). Retrying...")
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
