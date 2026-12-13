#!/usr/bin/env python3

from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[2]

SRC = ROOT / "hmi/src/nspanel_landscape/pages"
PAGE = SRC / "buttonpage04.page.toml"
EVENTS = SRC / "buttonpage04.nx"
BLUEPRINT = ROOT / "nspanel_easy_blueprint.yaml"

buttons = [
    ("mikk_day",   "День",  "#EDF3F8"),
    ("mikk_eve",   "Вечер", "#FFBE5A"),
    ("mikk_night", "Ночь",  "#82AFFF"),
    ("mikk_off",   "Выкл.", "#FF6464"),
    ("mikk_door",  "Порог", "#A0AFBF"),
]

page = PAGE.read_text().rstrip()
events = EVENTS.read_text().rstrip()
blueprint = BLUEPRINT.read_text()

assert 'name = "mikk_label"' in page
assert 'name = "mikk_day"' not in page
assert "on mikk_day.up:" not in events
assert "alias: H47E MIKK quick actions" not in blueprint

# Add five buttons at the end.
# Existing component IDs stay unchanged.

for i, (name, label, color) in enumerate(buttons):

    x = 15 + i * 92

    page += f'''

[[component]]
name = "{name}"
type = "button"
sendkey = 3
x = {x}
y = 250
w = 82
h = 55
sta = 1
style = 0
font = "font-01"
bco = "#252525"
bco2 = "#203B36"
pco = "{color}"
pco2 = "#ffffff"
xcen = 1
ycen = 1
txt = "{label}"
txt_maxl = 20'''

    # Send the same event format as original buttons.

    events += f'''

on {name}.up:
  if(api==1)
  {{
    lastclick.txt="buttonpage04,short_click,{name}"
    printh 92
    prints "localevent",0
    printh 00
    prints lastclick.txt,0
    printh 00
    printh FF FF FF
  }}'''

# Hide the original page index.

anchor = "  dim=brightness\n  sendme"

assert events.count(anchor) == 1

events = events.replace(
    anchor,
    "  vis page_index,0\n" + anchor,
    1
)

# Handle new buttons before the regular
# eight-slot button page handler.

anchor = '''                      - alias: Buttons pages
                        conditions:
                          - '{{ nspanel_event.page in pages.buttonpages }}'
'''

assert blueprint.count(anchor) == 1

handler = '''                      - alias: H47E MIKK quick actions
                        conditions:
                          - >-
                            {{
                              nspanel_event.page == "buttonpage04" and
                              nspanel_event.command == "short_click" and
                              nspanel_event.component in
                              ["mikk_day", "mikk_eve", "mikk_night", "mikk_off", "mikk_door"]
                            }}
                        sequence:
                          - choose:
                              - conditions: '{{ nspanel_event.component == "mikk_day" }}'
                                sequence:
                                  - action: script.turn_on
                                    target:
                                      entity_id: script.nspanel_mikk_day
                              - conditions: '{{ nspanel_event.component == "mikk_eve" }}'
                                sequence:
                                  - action: script.turn_on
                                    target:
                                      entity_id: script.nspanel_mikk_evening
                              - conditions: '{{ nspanel_event.component == "mikk_night" }}'
                                sequence:
                                  - action: script.turn_on
                                    target:
                                      entity_id: script.nspanel_mikk_night
                              - conditions: '{{ nspanel_event.component == "mikk_off" }}'
                                sequence:
                                  - action: script.turn_on
                                    target:
                                      entity_id: script.nspanel_mikk_off
                              - conditions: '{{ nspanel_event.component == "mikk_door" }}'
                                sequence:
                                  - action: light.toggle
                                    target:
                                      entity_id: light.28d12726f876_light

'''

blueprint = blueprint.replace(
    anchor,
    handler + anchor,
    1
)

# Validate TOML before writing.

tomllib.loads(page)

PAGE.write_text(page.rstrip() + "\n")
EVENTS.write_text(events.rstrip() + "\n")
BLUEPRINT.write_text(blueprint.rstrip() + "\n")

print("OK: 5 MIKK action buttons added")
print("OK: Blueprint handlers added")
print("OK: Page index hidden")
print("OK: Existing component IDs preserved")
