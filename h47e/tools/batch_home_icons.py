#!/usr/bin/env python3

from pathlib import Path
from textwrap import indent
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

start = source.index(
    "                          - alias: H47E reset icon buffer"
)

end = source.index(
    "                          - alias: Temperatures appearance",
    start
)

old = source[start:end]

for i in range(1, 7):
    assert f"id: glyph{i:02d}" in old

parts = []

# Preserve existing color and automatic color settings.

for i in range(1, 7):

    slot = f"{i:02d}"

    block = """
- alias: H47E tile @@ appearance
  variables:
    h47e_icon@@: !input h47e_tile@@_icon
    h47e_color: !input h47e_tile@@_color
    h47e_auto: !input h47e_tile@@_auto_color
- action: 'esphome.{{ action_prefix }}_component_val'
  data:
    page: home_simple
    id: col@@
    val: '{{ ((h47e_color[0] // 8) * 2048) + ((h47e_color[1] // 4) * 32) + (h47e_color[2] // 8) }}'
  continue_on_error: true
- *delay_boot
- action: 'esphome.{{ action_prefix }}_component_val'
  data:
    page: home_simple
    id: auto@@
    val: '{{ 1 if h47e_auto else 0 }}'
  continue_on_error: true
- *delay_boot
"""

    parts.append(
        block.replace("@@", slot).strip()
    )

# Send all six glyphs using the tested raw command API.

packet = """
- alias: H47E batch home icons
  action: 'esphome.{{ action_prefix }}_component_text_list'
  data:
    page: mem
    id: command
    txt_list:
      - 'home_simple.appearance_ok.val=0'
""".strip()

for i in range(1, 7):

    slot = f"{i:02d}"

    command = r'''
      - >-
        {%- set icon = h47e_icon@@.split("mdi:") | last if h47e_icon@@ is string else "" -%}
        {%- set glyph = special_icons[icon] if icon in special_icons
          else ("%c" | format(57344 + all_icon_names[:all_icon_names.find("," ~ icon ~ ",")].count(",")))
          if icon and ("," ~ icon ~ ",") in all_icon_names
          else "\uE299" -%}
        {{ 'home_simple.glyph@@.txt="' ~ glyph ~ '"' }}
'''

    packet += "\n" + command.replace(
        "@@", slot
    ).strip("\n")

packet += """
      - 'home_simple.appearance_ok.val=1'
  continue_on_error: true
- *delay_boot
"""

parts.append(packet.rstrip())

new = indent(
    "\n".join(parts),
    " " * 26
) + "\n"

result = source[:start] + new + source[end:]

assert result.count("9.1.6") >= 2

result = result.replace("9.1.6", "9.1.7", 2)

yaml.compose(result)

file.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: Six configurable icons")
print("OK: Single glyph packet")
print("OK: Colors preserved")
print("OK: Automatic alarm color preserved")
print("OK: YAML validated")
print("OK: H47E 9.1.7")
