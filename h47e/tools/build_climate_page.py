#!/usr/bin/env python3

from pathlib import Path
from PIL import Image, ImageDraw
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]

SRC = ROOT / "hmi/src/nspanel_landscape"
PICS = SRC / "pictures"

PAGE = SRC / "pages/entitypage01.page.toml"
EVENTS = SRC / "pages/entitypage01.nx"
APP = SRC / "app.toml"

rooms = [
    ("Гостиная", 17, 48),
    ("Спальня", 232, 48),
    ("Детская", 17, 180),
    ("Душевая", 232, 180),
]

W = 206
H = 122

app = APP.read_text()

assert len(tomllib.loads(app)["pictures"]) == 164

# Background resources for both themes.

for slot, base, light in [
    (164, 0, False),
    (165, 48, True)
]:

    image = Image.open(
        PICS / f"picture-{base:04d}.png"
    ).convert("RGB")

    assert image.size == (480, 320)

    draw = ImageDraw.Draw(image)

    for name, x, y in rooms:

        draw.rounded_rectangle(
            (x, y, x+W-1, y+H-1),
            radius=10,
            fill="#E2E5E8" if light else "#252525"
        )

        draw.line(
            (x+12, y+40, x+W-13, y+40),
            fill="#BAC1C9" if light else "#414B5A",
            width=1
        )

        draw.line(
            (x+110, y+51, x+110, y+108),
            fill="#BAC1C9" if light else "#414B5A",
            width=1
        )

    target = PICS / f"picture-{slot:04d}.png"
    image.save(target)

    print(f"OK: {target.name}")

anchor = '    "picture-0163",'

assert app.count(anchor) == 1

app = app.replace(
    anchor,
    anchor + '\n    "picture-0164",\n    "picture-0165",',
    1
)

tomllib.loads(app)

# Keep all original component IDs.

parts = PAGE.read_text().split("[[component]]")

def update(part, values):

    for key, value in values.items():

        pattern = rf"^{key}\s*=.*$"
        line = f"{key} = {value}"

        if re.search(pattern, part, re.M):
            part = re.sub(
                pattern, line, part, flags=re.M
            )
        else:
            part = part.rstrip() + "\n" + line + "\n\n"

    return part

changed = 0

for i, part in enumerate(parts):

    match = re.search(
        r'^name = "value(0[1-8])(_label|_icon)?"$',
        part,
        re.M
    )

    if not match:
        continue

    number = int(match.group(1))
    role = match.group(2) or "value"

    room = (number - 1) // 2
    humidity = number % 2 == 0

    _, x, y = rooms[room]

    if role == "_icon":

        values = {
            "x": x + (118 if humidity else 10),
            "y": y + 49,
            "w": 28,
            "h": 28,
            "xcen": 1,
            "ycen": 1,
            "pco": '"#82AFFF"' if humidity
                   else '"#FFBE5A"'
        }

    elif role == "value":

        values = {
            "x": x + (118 if humidity else 10),
            "y": y + 78,
            "w": 78 if humidity else 96,
            "h": 34,
            "font": '"font-03"',
            "xcen": 1,
            "ycen": 1,
            "isbr": 0,
            "pco": '"#82AFFF"' if humidity
                   else '"#EDF3F8"'
        }

    else:

        # Keep original dynamic labels, but hide
        # them during page initialization.
        values = {
            "x": x+12,
            "y": y+9,
            "w": 180,
            "h": 26,
            "font": '"font-02"'
        }

    values["picc"] = '"picture-0164"'

    parts[i] = update(part, values)
    changed += 1

assert changed == 24, changed

# Add fixed room titles after original components.

for i, (name, x, y) in enumerate(rooms, 1):

    parts.append(f'''
name = "room{i}"
type = "text"
sendkey = 0
x = {x+12}
y = {y+9}
w = 182
h = 28
sta = 0
font = "font-02"
picc = "picture-0164"
pco = "#EDF3F8"
xcen = 0
ycen = 1
txt = "{name}"
txt_maxl = 40

''')

page = "[[component]]".join(parts)
page = page.rstrip() + "\n"

parsed = tomllib.loads(page)

# Check card boundaries.

for name, x, y in rooms:
    assert x+W <= 438
    assert y+H <= 320

# Preserve original swipe and back events.
# Override only the page appearance.

events = EVENTS.read_text()

anchor = "  dim=brightness\n  sendme"

assert events.count(anchor) == 1

code = [
    "  if(theme==1)",
    "  {",
    "    b[0].pic=165",
    "  }else",
    "  {",
    "    b[0].pic=164",
    "  }"
]

for n in range(1, 9):

    v = f"value{n:02d}"

    code += [
        f"  vis {v}_label,0",
        "  if(theme==1)",
        "  {",
        f"    {v}.picc=165",
        f"    {v}_icon.picc=165",
        "  }else",
        "  {",
        f"    {v}.picc=164",
        f"    {v}_icon.picc=164",
        "  }"
    ]

    # RGB565 temperature and humidity icon colors.
    color = 34175 if n % 2 == 0 else 64971

    code.append(f"  {v}_icon.pco={color}")

    code += [
        "  if(theme==0)",
        "  {",
        f"    {v}.pco={34175 if n % 2 == 0 else 65535}",
        "  }"
    ]

for n in range(1, 5):

    code += [
        "  if(theme==1)",
        "  {",
        f"    room{n}.picc=165",
        f"    room{n}.pco=color_pco_main",
        "  }"
    ]

code += ["  vis page_index,0"]

events = events.replace(
    anchor,
    "\n".join(code) + "\n" + anchor,
    1
)

APP.write_text(app.rstrip() + "\n")
PAGE.write_text(page)
EVENTS.write_text(events.rstrip() + "\n")

print("OK: 4 climate cards")
print("OK: 8 sensor values preserved")
print("OK: 24 original components updated")
print("OK: Right boundary <= 438px")
print("OK: Existing component IDs preserved")
