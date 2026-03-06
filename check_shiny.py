#!/usr/bin/env python3
"""Check if Charmander is shiny by comparing sprite region against reference.

Usage:
    python3 check_shiny.py              # capture + check
    python3 check_shiny.py image.png    # check existing image
"""

import subprocess
import sys
import tempfile
from PIL import Image

SPRITE_REGION = (210, 220, 935, 620)
REFERENCE_PATH = "/home/vboxuser/repos/shiny-grind/reference_charmander.png"


def capture_frame(output_path):
    subprocess.run([
        "ffmpeg", "-y", "-f", "v4l2", "-video_size", "1920x1080",
        "-i", "/dev/video0", "-frames:v", "10", "-update", "1", output_path
    ], capture_output=True, timeout=10)


def compare_sprite(ref_path, img_path):
    """Compare sprite region and return match percentage."""
    ref = Image.open(ref_path).crop(SPRITE_REGION)
    img = Image.open(img_path).crop(SPRITE_REGION)
    ref_pixels = ref.load()
    img_pixels = img.load()
    w, h = ref.size
    total = w * h
    matching = 0
    for y in range(h):
        for x in range(w):
            if ref_pixels[x, y] == img_pixels[x, y]:
                matching += 1
    return matching / total * 100


def check_shiny(image_path=None):
    if image_path is None:
        image_path = tempfile.mktemp(suffix=".png")
        capture_frame(image_path)

    pct = compare_sprite(REFERENCE_PATH, image_path)
    if pct == 100:
        print(f"Normal Charmander ({pct:.1f}% match)")
        return False
    elif pct >= 50:
        print(f"DIFFERENT — possible shiny! ({pct:.1f}% match)")
        return True
    else:
        print(f"Wrong screen or bad capture ({pct:.1f}% match)")
        return None


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    check_shiny(path)
