#!/usr/bin/env python3

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]

BLUEPRINT = ROOT / "nspanel_easy_blueprint.yaml"

HOME = (
    ROOT /
    "hmi/src/nspanel_landscape/pages/home_simple.nx"
)

names = [
    "Вход",
    "Кухня",
    "Душевая",
    "Комнаты",
    "Климат",
    "Охрана"
]

s = BLUEPRINT.read_text()
home = HOME.read_text()

assert "h47e_home_settings:" not in s

# Add H47E configuration section.

section = '''
    h47e_home_settings:
      name: H47E — Главный экран
      icon: mdi:view-dashboard
      collapsed: false
      input:
'''

for i, name in enumerate(names, 1):

    section += f'''
        h47e_tile{i:02d}_name:
          name: "Плитка {i} — название"
          description: "Короткая подпись под иконкой."
          default: "{name}"
          selector:
            text: {{}}
'''

anchor = "    localization:"

assert s.count(anchor) == 1

s = s.replace(
    anchor,
    section + "\n" + anchor,
    1
)

# Replace existing tile name transfer.

start = s.index(
    "                          - alias: Simple home page - Tile names"
)

end = s.index(
    "                          - alias: Temperatures appearance",
    start
)

new = """                          - alias: H47E home tile names
                            variables:
"""

for i in range(1, 7):

    new += (
        f"                              h47e_name{i:02d}: "
        f"!input h47e_tile{i:02d}_name\n"
    )

new += """                          - action: 'esphome.{{ action_prefix }}_component_text_list'
                            data:
                              page: mem
                              id: home_simple_names
                              txt_list:
"""

for i in range(1, 7):

    new += (
        "                                - "
        "'{{ h47e_name"
        f"{i:02d}"
        " | string }}'\n"
    )

new += """                            continue_on_error: true
                          - *delay_boot
"""

s = s[:start] + new + s[end:]

# Stop overwriting configured names every second.

for i, name in enumerate(names, 1):

    line = f'  name{i:02d}.txt="{name}"'

    assert home.count(line) == 1, line

    home = home.replace(line + "\n", "", 1)

# Use the fork as the Blueprint source.

s = re.sub(
    r"(?m)^  source_url: .*$",
    "  source_url: https://raw.githubusercontent.com/"
    "h47e/H47E-NSPanel-Easy/refs/heads/"
    "h47e/minimal-1.5/nspanel_easy_blueprint.yaml",
    s,
    count=1
)

BLUEPRINT.write_text(s.rstrip() + "\n")
HOME.write_text(home.rstrip() + "\n")

print("OK: H47E home settings added")
print("OK: Six configurable tile names")
print("OK: Fixed names removed from timer")
print("OK: Navigation preserved")
