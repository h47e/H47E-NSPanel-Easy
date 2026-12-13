#!/usr/bin/env python3

from pathlib import Path
import subprocess
import shutil

root = Path(__file__).resolve().parents[2]
pictures = root / "hmi/src/nspanel_landscape/pictures"

magick = shutil.which("magick") or shutil.which("convert")
assert magick, "ImageMagick not found"

background = pictures / "picture-0000.png"

positions = [
    (17, 65),
    (124, 65),
    (231, 65),
    (338, 65),
    (17, 196),
    (124, 196),
    (231, 196),
    (338, 196),
]

for slot, active in [(46, False), (47, True)]:

    color = "#203B36" if active else "#252525"

    args = [
        magick,
        str(background),
        "-fill", color,
        "-stroke", "none",
    ]

    for x, y in positions:
        args += [
            "-draw",
            f"roundrectangle {x},{y} {x+99},{y+99} 10,10"
        ]

    if active:
        args += ["-fill", "#6BDFC5"]

        for x, y in positions:
            args += [
                "-draw",
                f"roundrectangle {x+14},{y+91} {x+85},{y+93} 1,1"
            ]

    target = pictures / f"picture-{slot:04d}.png"

    args += ["-depth", "8", f"PNG24:{target}"]

    subprocess.run(args, check=True)

    print(f"OK: {target.name}")

print("OK: H47E Alpha 7 room tiles")
