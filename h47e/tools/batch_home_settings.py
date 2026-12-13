#!/usr/bin/env python3

from pathlib import Path
from textwrap import indent
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

start = source.index(
    "                          - alias: H47E tile 01 navigation"
)

end = source.index(
    "                          - alias: H47E batch home icons",
    start
)

old = source[start:end]

assert old.count("_component_val'") == 18

variables = [
    "- alias: H47E home settings variables",
    "  variables:"
]

navigation = [
    "- alias: H47E batch home navigation",
    "  action: 'esphome.{{ action_prefix }}_component_text_list'",
    "  data:",
    "    page: mem",
    "    id: command",
    "    txt_list:"
]

colors = [
    "- alias: H47E batch home colors",
    "  action: 'esphome.{{ action_prefix }}_component_text_list'",
    "  data:",
    "    page: mem",
    "    id: command",
    "    txt_list:"
]

for i in range(1, 7):

    slot = f"{i:02d}"

    variables.extend([
        f"    h47e_nav{slot}: !input h47e_tile{slot}_page",
        f"    h47e_icon{slot}: !input h47e_tile{slot}_icon",
        f"    h47e_rgb{slot}: !input h47e_tile{slot}_color",
        f"    h47e_auto{slot}: !input h47e_tile{slot}_auto_color"
    ])

    nav = (
        '      - "home_simple.nav@@.val='
        '{{ h47e_nav@@ | int }}"'
    ).replace("@@", slot)

    navigation.append(nav)

    rgb = (
        '      - "home_simple.col@@.val='
        '{{ ((h47e_rgb@@[0] // 8) * 2048) + '
        '((h47e_rgb@@[1] // 4) * 32) + '
        '(h47e_rgb@@[2] // 8) }}"'
    ).replace("@@", slot)

    auto = (
        '      - "home_simple.auto@@.val='
        '{{ 1 if h47e_auto@@ else 0 }}"'
    ).replace("@@", slot)

    colors.extend([rgb, auto])

for packet in (navigation, colors):
    packet.extend([
        "  continue_on_error: true",
        "- *delay_boot"
    ])

new = indent(
    "\n".join(variables + navigation + colors),
    " " * 26
) + "\n"

result = source[:start] + new + source[end:]

# Preserve the existing icon packet.

assert result.endswith(source[end:])

assert result.count("9.1.7") >= 2

result = result.replace("9.1.7", "9.1.8", 2)

# Validate YAML syntax.

yaml.compose(result)

file.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: 6 navigation commands")
print("OK: 12 color commands")
print("OK: Two separate packets")
print("OK: Icon packet unchanged")
print("OK: YAML validated")
print("OK: H47E 9.1.8")
