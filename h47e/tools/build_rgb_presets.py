#!/usr/bin/env python3

from pathlib import Path
import subprocess
import shutil
import tomllib

root = Path(__file__).resolve().parents[2]
base = root / "hmi/src/nspanel_landscape"
pics = base / "pictures"

magick = shutil.which("magick") or shutil.which("convert")
assert magick, "ImageMagick not found"

page = base / "pages/light.page.toml"
events = base / "pages/light.nx"
app = base / "app.toml"

page_text = page.read_text()
event_text = events.read_text()
app_text = app.read_text()

assert 'name = "rgb01"' not in page_text
assert "on rgb01.up:" not in event_text

colors = [
    ("#FF0000", 255, 0, 0),
    ("#FF8000", 255, 128, 0),
    ("#FFFF00", 255, 255, 0),
    ("#00FF00", 0, 255, 0),
    ("#00FFFF", 0, 255, 255),
    ("#0066FF", 0, 102, 255),
    ("#AA00FF", 170, 0, 255),
    ("#FFFFFF", 255, 255, 255),
]

registered = tomllib.loads(app_text)["pictures"]
first_slot = len(registered)

assert first_slot == 152, "Unexpected picture count"

names = []
components = []
handlers = []
rgb_names = []

for i, (color, r, g, b) in enumerate(colors):

    name = f"rgb{i+1:02d}"
    picture = f"picture-{first_slot+i:04d}"

    x = 86 if i < 4 else 354
    y = 110 + (i % 4) * 50

    names.append(picture)
    rgb_names.append(name)

    subprocess.run([
        magick,
        str(pics / "picture-0000.png"),
        "-crop", f"40x40+{x}+{y}",
        "+repage",
        "-fill", color,
        "-stroke", "#808080",
        "-strokewidth", "1",
        "-draw", "circle 20,20 20,2",
        "-depth", "8",
        f"PNG24:{pics / (picture + '.png')}"
    ], check=True)

    components.append(f"""
[[component]]
name = "{name}"
type = "picture"
sendkey = 3
x = {x}
y = {y}
w = 40
h = 40
pic = "{picture}"
""")

    handlers.append(f"""
on {name}.up:
  if(api==1)
  {{
    if(color_button.val==1)
    {{
      tm_poll.en=0
      va_active.val=0
      r.val={r}
      g.val={g}
      b.val={b}
      click rgb888to565,0
      cirs 355,78,24,rgb565.val
      click sub_send,1
    }}
  }}
""")

    print(f"OK: {name} -> {picture} ({color})")

# Register pictures without changing existing IDs.
anchor = '    "picture-0151",\n'
assert app_text.count(anchor) == 1

app_text = app_text.replace(
    anchor,
    anchor + "".join(f'    "{n}",\n' for n in names),
    1
)

# Show and hide RGB presets together with color wheel.
import re

pattern = r"(?m)^([ \t]*)vis colorwheel,([01])(?:[ \t]*)$"

def add_visibility(match):
    indent, visible = match.groups()

    return match.group(0) + "".join(
        f"\n{indent}vis {name},{visible}"
        for name in rgb_names
    )

assert "vis colorwheel,0" in event_text
assert "vis colorwheel,1" in event_text

event_text = re.sub(
    pattern,
    add_visibility,
    event_text
)

page_text += "\n".join(components)
event_text += "\n".join(handlers)

# Validate TOML before saving.
tomllib.loads(page_text)
tomllib.loads(app_text)

page.write_text(page_text)
events.write_text(event_text)
app.write_text(app_text)

print("OK: Alpha 8.2 RGB presets")
