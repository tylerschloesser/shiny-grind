#!/usr/bin/env python3
"""Shiny Charmander grinder. Run with sudo."""

import nxbt
import time
import subprocess
import shutil
import os
import signal
from PIL import Image

REFERENCE_PATH = "/home/vboxuser/repos/shiny-grind/reference_charmander.png"
SPRITE_REGION = (466, 304, 860, 570)
CAPTURE_PATH = "/home/vboxuser/repos/shiny-grind/current_capture.png"


def start_ffplay():
    return subprocess.Popen(
        ["ffplay", "-f", "v4l2", "-video_size", "1920x1080", "-i", "/dev/video0"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def stop_ffplay(proc):
    if proc:
        proc.terminate()
        proc.wait()


def capture_frame():
    subprocess.run([
        "ffmpeg", "-y", "-f", "v4l2", "-video_size", "1920x1080",
        "-i", "/dev/video0", "-frames:v", "10", "-update", "1", CAPTURE_PATH,
    ], capture_output=True, timeout=10)


def is_match():
    ref = Image.open(REFERENCE_PATH)
    img = Image.open(CAPTURE_PATH)
    x1, y1, x2, y2 = SPRITE_REGION
    return ref.crop((x1, y1, x2, y2)).tobytes() == img.crop((x1, y1, x2, y2)).tobytes()


def run(nx, ctrl, ffplay_proc):
    """Run the button sequence. Returns (is_normal, ffplay_proc)."""

    # Soft reset: A + B + Start + Select
    print("Soft resetting...")
    nx.press_buttons(ctrl, [nxbt.Buttons.A, nxbt.Buttons.B, nxbt.Buttons.PLUS, nxbt.Buttons.MINUS])
    time.sleep(1)

    # === SEQUENCE STARTS HERE ===
    time.sleep(3)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(2)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(1)
    nx.press_buttons(ctrl, [nxbt.Buttons.B])
    time.sleep(1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.5)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(2)
    nx.press_buttons(ctrl, [nxbt.Buttons.B])
    time.sleep(2)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(2)
    nx.press_buttons(ctrl, [nxbt.Buttons.PLUS])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.5)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(0.1)
    nx.press_buttons(ctrl, [nxbt.Buttons.A])
    time.sleep(2)

    # === SEQUENCE ENDS HERE ===

    # Stop ffplay, capture, restart ffplay
    print("Checking screenshot...")
    stop_ffplay(ffplay_proc)
    capture_frame()
    ffplay_proc = start_ffplay()

    if is_match():
        print("Normal Charmander. Resetting...")
        return True, ffplay_proc
    else:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        save_path = f"/home/vboxuser/repos/shiny-grind/shiny_candidate_{timestamp}.png"
        shutil.copy(CAPTURE_PATH, save_path)
        print(f"DIFFERENT! Saved to {save_path}")
        return False, ffplay_proc


def main():
    print("Starting video feed...")
    ffplay_proc = start_ffplay()
    time.sleep(2)

    nx = nxbt.Nxbt()
    ctrl = nx.create_controller(nxbt.PRO_CONTROLLER)
    print("Waiting for connection...")
    nx.wait_for_connection(ctrl)
    print("Connected!")
    time.sleep(2)

    attempt = 0
    try:
        while True:
            attempt += 1
            print(f"\n=== Attempt {attempt} ===")
            is_normal, ffplay_proc = run(nx, ctrl, ffplay_proc)
            if not is_normal:
                print("Possible shiny found! Stopping.")
                break
    finally:
        print(f"Total attempts: {attempt}")
        stop_ffplay(ffplay_proc)


if __name__ == "__main__":
    main()
