#!/usr/bin/env python3

from pathlib import Path
import subprocess
import shutil

root = Path(__file__).resolve().parents[2]
pics = root / "hmi/src/nspanel_landscape/pictures"

magick = shutil.which("magick") or shutil.which("convert")
assert magick, "ImageMagick not found"

def generate(slot, *args):
    target = pics / f"picture-{slot:04d}.png"

    subprocess.run([
        magick,
        *args,
        "-depth", "8",
        f"PNG24:{target}"
    ], check=True)

    print(f"OK: {target.name}")

# Brightness - dark theme
generate(28, "-size", "320x44", "xc:#303030")
generate(29, "-size", "320x44", "xc:#6BDFC5")

# Brightness - light theme
generate(72, "-size", "320x44", "xc:#D0D0D0")
generate(73, "-size", "320x44", "xc:#279F91")

# Temperature: cold left, warm right.
# Existing Nextion handler reverses the value.
for slot in (21, 71):
    generate(
        slot,
        "-size", "44x320",
        "gradient:#BDD8FF-#FFA243",
        "-rotate", "-90",
        "-resize", "320x44!"
    )

# Temperature cursor
generate(95, "-size", "4x32", "xc:#FFFFFF")

print("OK: H47E horizontal sliders")
