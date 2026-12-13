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
APP = SRC / "app.toml"

CPP = ROOT / "components/nspanel_easy/page_buttons.cpp"

positions = [
    (15, 48, 146, 83),
    (167, 48, 146, 83),
    (319, 48, 146, 83),

    (15, 165, 82, 70),
    (107, 165, 82, 70),
    (199, 165, 82, 70),
    (291, 165, 82, 70),
    (383, 165, 82, 70),
]

# Ensure picture IDs match their actual indices.
app = APP.read_text()
app_data = tomllib.loads(app)

assert len(app_data["pictures"]) == 160, (
    "Unexpected picture count"
)

# Dark and light theme resources.
themes = [
    (160, False, False),
    (161, True, False),
    (162, False, True),
    (163, True, True),
]

for slot, active, light in themes:

    base = 48 if light else 0

    image = Image.open(
        PICS / f"picture-{base:04d}.png"
    ).convert("RGB")

    draw = ImageDraw.Draw(image)

    if light:
        color = "#C4E4DF" if active else "#E2E5E8"
    else:
        color = "#203B36" if active else "#252525"

    for x, y, w, h in positions:

        draw.rounded_rectangle(
            (x, y, x+w-1, y+h-1),
            radius=8,
            fill=color
        )

        if active:
            draw.rounded_rectangle(
                (x+12, y+h-7, x+w-13, y+h-5),
                radius=1,
                fill="#6BDFC5"
            )

    target = PICS / f"picture-{slot:04d}.png"
    image.save(target)

    print(f"OK: {target.name}")

anchor = '    "picture-0159",'

assert app.count(anchor) == 1

app = app.replace(
    anchor,
    anchor + "\n" + "\n".join(
        f'    "picture-{n:04d}",'
        for n in range(160, 164)
    ),
    1
)

tomllib.loads(app)

# Update coordinates without changing component IDs.
parts = PAGE.read_text().split("[[component]]")

def update(part, values):

    for key, value in values.items():

        line = f"{key} = {value}"
        pattern = rf"^{key}\s*=.*$"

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
        r'^name = "button(0[1-8])(pic|icon|text|bri)?"$',
        part,
        re.M
    )

    if match:

        slot = int(match.group(1)) - 1
        role = match.group(2) or "hotspot"

        x, y, w, h = positions[slot]

        values = {}

        if role in ("pic", "hotspot"):
            values = {
                "x": x,
                "y": y,
                "w": w,
                "h": h
            }

        elif slot < 3:

            if role == "icon":
                values = {
                    "x": x+10,
                    "y": y+5,
                    "w": 52,
                    "h": 48
                }

            elif role == "bri":
                values = {
                    "x": x+70,
                    "y": y+12,
                    "w": 65,
                    "h": 30,
                    "font": '"font-02"',
                    "xcen": 1
                }

            elif role == "text":
                values = {
                    "x": x+4,
                    "y": y+54,
                    "w": w-8,
                    "h": 21
                }

        else:

            if role == "icon":
                values = {
                    "x": x+5,
                    "y": y+5,
                    "w": 32,
                    "h": 32,
                    "font": '"font-08"'
                }

            elif role == "bri":
                values = {
                    "x": x+39,
                    "y": y+6,
                    "w": 40,
                    "h": 22,
                    "font": '"font-00"',
                    "xcen": 1
                }

            elif role == "text":
                values = {
                    "x": x+2,
                    "y": y+42,
                    "w": w-4,
                    "h": 21
                }

        if role != "hotspot":
            values["picc"] = '"picture-0160"'

        parts[i] = update(part, values)
        changed += 1

    elif 'name = "page_index"' in part:

        parts[i] = update(part, {
            "x": 190,
            "y": 303,
            "w": 100,
            "h": 17
        })

assert changed == 40, changed

# New static section label.
parts.append('''
name = "mikk_label"
type = "text"
x = 15
y = 140
w = 320
h = 22
sta = 0
font = "font-00"
picc = "picture-0000"
pco = "#A0AFBF"
xcen = 0
ycen = 1
txt = "Отдельные светильники"
txt_maxl = 60

''')

page = "[[component]]".join(parts)
tomllib.loads(page)

# Change the initial background for page 04 only.
events = EVENTS.read_text()

anchor = "b[sys3].picc=pic_button_off"

assert events.count(anchor) == 4

events = events.replace(
    anchor,
    """if(theme==1)
      {
        b[sys3].picc=162
      }else
      {
        b[sys3].picc=160
      }"""
)

# Theme-dependent section label.
anchor = "  dim=brightness\n  sendme"

assert events.count(anchor) == 1

events = events.replace(
    anchor,
    """  if(theme==1)
  {
    mikk_label.picc=pic_background_main
    mikk_label.pco=color_pco_main
  }
  dim=brightness
  sendme""",
    1
)

# Use custom backgrounds on page 04 only.
cpp = CPP.read_text()

anchor = (
    "const uint16_t pic_id = effective_state "
    "? button_pressed_pic_id : button_pic_id;"
)

replacement = """const bool mikk_page =
      page_id == get_page_id("buttonpage04");

  const uint16_t pic_id = mikk_page
      ? (light_theme
          ? (effective_state ? 163 : 162)
          : (effective_state ? 161 : 160))
      : (effective_state
          ? button_pressed_pic_id
          : button_pic_id);"""

assert cpp.count(anchor) == 1

cpp = cpp.replace(anchor, replacement, 1)

# Smaller icons on individual lamp tiles.
anchor = (
    "nextion_display->set_component_font("
    "comp_icon, icon_font);"
)

assert cpp.count(anchor) == 1

cpp = cpp.replace(
    anchor,
    """const bool mikk_small_icon =
      mikk_page &&
      strlen(button_id) == 8 &&
      button_id[7] >= '4' &&
      button_id[7] <= '8';

  nextion_display->set_component_font(
      comp_icon, mikk_small_icon ? 8 : icon_font);""",
    1
)

APP.write_text(app)
PAGE.write_text(page.rstrip() + "\n")
EVENTS.write_text(events)
CPP.write_text(cpp)

print("OK: MIKK layout generated")
print("OK: Existing component IDs preserved")
print("OK: Other room pages unchanged")
