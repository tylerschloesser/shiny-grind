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

SPRITE_REGION = (466, 304, 860, 570)
REFERENCE_PATH = "/home/vboxuser/repos/shiny-grind/reference_charmander.png"


def capture_frame(output_path):
    subprocess.run([
        "ffmpeg", "-y", "-f", "v4l2", "-video_size", "1920x1080",
        "-i", "/dev/video0", "-frames:v", "10", "-update", "1", output_path
    ], capture_output=True, timeout=10)


def check_shiny(image_path=None):
    if image_path is None:
        image_path = tempfile.mktemp(suffix=".png")
        capture_frame(image_path)

    ref = Image.open(REFERENCE_PATH)
    img = Image.open(image_path)
    x1, y1, x2, y2 = SPRITE_REGION

    ref_crop = ref.crop((x1, y1, x2, y2))
    img_crop = img.crop((x1, y1, x2, y2))

    match = ref_crop.tobytes() == img_crop.tobytes()
    print(f"Result: {'Normal' if match else 'DIFFERENT — possible shiny!'}")
    return not match


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    check_shiny(path)
