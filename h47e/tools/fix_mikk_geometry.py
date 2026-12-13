#!/usr/bin/env python3

from pathlib import Path
from PIL import Image, ImageDraw
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "hmi/src/nspanel_landscape"
PICS = SRC / "pictures"

PAGE = SRC / "pages/buttonpage04.page.toml"
EVENTS = SRC / "pages/buttonpage04.nx"

groups = [
    (17 + i*143, 48, 135, 83)
    for i in range(3)
]

lamps = [
    (17 + i*86, 165, 77, 70)
    for i in range(5)
]

actions = [
    (17 + i*86, 250, 77, 55)
    for i in range(5)
]

positions = groups + lamps

action_names = [
    "mikk_day",
    "mikk_eve",
    "mikk_night",
    "mikk_off",
    "mikk_door"
]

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
        r'^name = "([^"]+)"$',
        part,
        re.M
    )

    if not match:
        continue

    name = match.group(1)

    m = re.fullmatch(
        r"button(0[1-8])(pic|icon|text|bri)?",
        name
    )

    if m:
        slot = int(m.group(1)) - 1
        role = m.group(2) or "hotspot"

        x, y, w, h = positions[slot]

        if role in ("pic", "hotspot"):
            values = dict(x=x, y=y, w=w, h=h)

        elif role == "icon":
            if slot < 3:
                values = dict(
                    x=x+6, y=y+5,
                    w=52, h=48
                )
            else:
                values = dict(
                    x=x+3, y=y+5,
                    w=32, h=32
                )

        elif role == "bri":
            if slot < 3:
                values = dict(
                    x=x+59, y=y+12,
                    w=71, h=30
                )
            else:
                values = dict(
                    x=x+35, y=y+6,
                    w=40, h=22
                )

        else:
            values = dict(
                x=x+2,
                y=y+(54 if slot < 3 else 42),
                w=w-4,
                h=21
            )

        parts[i] = update(part, values)
        changed += 1

    elif name in action_names:

        slot = action_names.index(name)
        x, y, w, h = actions[slot]

        parts[i] = update(part, {
            "x": x,
            "y": y,
            "w": w,
            "h": h,
            "sta": 0,
            "picc": '"picture-0160"',
            "picc2": '"picture-0161"'
        })

        changed += 1

    elif name == "mikk_label":

        parts[i] = update(part, {"x": 17})

assert changed == 45, changed

page = "[[component]]".join(parts)
page = page.rstrip() + "\n"

parsed = tomllib.loads(page)

# Check right boundaries.

for component in parsed["component"]:

    name = component["name"]

    if (
        re.fullmatch(
            r"button0[1-8](pic|icon|text|bri)?",
            name
        )
        or name in action_names
    ):
        right = component["x"] + component["w"]
        assert right <= 438, (name, right)

# Rebuild existing background resources.

for slot, active, light in [
    (160, False, False),
    (161, True, False),
    (162, False, True),
    (163, True, True),
]:

    base = 48 if light else 0

    image = Image.open(
        PICS / f"picture-{base:04d}.png"
    ).convert("RGB")

    assert image.size == (480, 320), image.size

    draw = ImageDraw.Draw(image)

    if light:
        color = "#C4E4DF" if active else "#E2E5E8"
    else:
        color = "#203B36" if active else "#252525"

    for x, y, w, h in positions + actions:

        draw.rounded_rectangle(
            (x, y, x+w-1, y+h-1),
            radius=8,
            fill=color
        )

    if active:
        for x, y, w, h in positions:

            draw.rounded_rectangle(
                (x+12, y+h-7, x+w-13, y+h-5),
                radius=1,
                fill="#6BDFC5"
            )

    target = PICS / f"picture-{slot:04d}.png"

    image.save(target)

    print(f"OK: {target.name}")

# Update action backgrounds for both themes.

events = EVENTS.read_text()

anchor = "  vis page_index,0"

assert events.count(anchor) == 1

theme_code = ["  if(theme==1)", "  {"]

for name in action_names:
    theme_code += [
        f"    {name}.picc=162",
        f"    {name}.picc2=163"
    ]

theme_code += ["  }"]

assert "mikk_day.picc=162" not in events

events = events.replace(
    anchor,
    "\n".join(theme_code) + "\n" + anchor,
    1
)

PAGE.write_text(page)
EVENTS.write_text(events.rstrip() + "\n")

print("OK: 45 components updated")
print("OK: Right boundary <= 438px")
print("OK: Rounded action buttons")
print("OK: Existing actions preserved")
