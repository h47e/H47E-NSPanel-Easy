#!/usr/bin/env python3

from pathlib import Path
import subprocess
import shutil
import tomllib
import yaml

root = Path(__file__).resolve().parents[2]
dev = root / "hmi/dev/pics"
hmi = root / "hmi/src/nspanel_landscape"
pictures = hmi / "pictures"

background = pictures / "picture-0136.png"

mapping = yaml.safe_load(
    (dev / "mapping.yaml").read_text()
)

app = hmi / "app.toml"
app_text = app.read_text()
app_data = tomllib.loads(app_text)

assert app_data["pictures"][136] == "picture-0136"

magick = shutil.which("magick") or shutil.which("convert")

if not magick:
    raise RuntimeError("ImageMagick not found")

weather = {}

for entry in mapping:
    slot = entry.get("dark")

    if (
        entry.get("id", "").startswith("weather_")
        and isinstance(slot, int)
        and 1 <= slot <= 15
        and not entry.get("placeholder", False)
    ):
        weather[slot] = dev / entry["src"]

assert len(weather) == 14

for slot in range(1, 16):

    # Deprecated windy icon uses fallback
    source = weather.get(slot, weather[1])

    assert source.is_file(), source

    target = pictures / f"picture-{136 + slot:04d}.png"

    subprocess.run([
        magick,
        str(background),
        str(source),
        "-geometry", "+14+34",
        "-composite",
        "-crop", "100x100+14+34",
        "+repage",
        "-alpha", "off",
        "-depth", "8",
        f"PNG24:{target}"
    ], check=True)

    print(f"OK: {source.name} -> {target.name}")

expected = [
    f"picture-{slot:04d}"
    for slot in range(137, 152)
]

registered = app_data["pictures"]

if len(registered) == 137:
    anchor = '    "picture-0136",\n'

    assert app_text.count(anchor) == 1

    extra = "".join(
        f'    "{name}",\n'
        for name in expected
    )

    app.write_text(
        app_text.replace(anchor, anchor + extra, 1)
    )

elif registered[137:152] != expected:
    raise RuntimeError("Picture index conflict")

print("OK: Minimal weather assets 137-151")
