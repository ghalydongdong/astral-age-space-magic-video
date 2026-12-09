#!/usr/bin/env python3
"""Entry for make.fun's "Astral Age Sprint: One Minute of Star Magic" bounty.

Copies the pre-made sheet of stills (keyframes.jpg, made from video.mp4
with the kit's exact ffmpeg commands) to /output/entry.png and prints it.
Gate: JPEG/PNG at most 1024x1024 px and 1,048,576 bytes.
"""

import os
import shutil

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "entry.png")
shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "keyframes.jpg"), out)
print(out)
