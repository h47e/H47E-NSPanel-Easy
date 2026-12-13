#!/usr/bin/env python3

from pathlib import Path
import re
import yaml
import tomllib

ROOT = Path(__file__).resolve().parents[2]

SRC = ROOT / "hmi/src/nspanel_landscape/pages"

PAGE = SRC / "home_simple.page.toml"
EVENTS = SRC / "home_simple.nx"
BLUEPRINT = ROOT / "nspanel_easy_blueprint.yaml"

page = PAGE.read_text().rstrip()
events = EVENTS.read_text()
bp = BLUEPRINT.read_text()

assert "h47e_tile01_icon:" not in bp

icons = [
    "mdi:door-open",
    "mdi:stove",
    "mdi:shower-head",
    "mdi:sofa",
    "mdi:thermometer",
    "mdi:shield-home"
]

# Blueprint configuration

for i, icon in enumerate(icons, 1):

    n = f"{i:02d}"

    anchor = f"        h47e_tile{n}_name:"

    assert bp.count(anchor) == 1

    block = f'''        h47e_tile{n}_icon:
          name: "Плитка {i} — иконка"
          description: "Выберите иконку главного экрана."
          default: "{icon}"
          selector:
            icon: {{}}

        h47e_tile{n}_color:
          name: "Плитка {i} — цвет иконки"
          description: "Выберите цвет иконки."
          default: [0, 229, 229]
          selector:
            color_rgb: {{}}

        h47e_tile{n}_auto_color:
          name: "Плитка {i} — цвет по состоянию"
          description: "Использовать цвет состояния сигнализации или пользовательской кнопки."
          default: {"true" if i == 6 else "false"}
          selector:
            boolean: {{}}

'''

    bp = bp.replace(
        anchor,
        block + anchor,
        1
    )

# Make icon components globally accessible.

for i in range(1, 7):

    n = f"{i:02d}"

    pattern = (
        rf'(?ms)(^\[\[component\]\]\n'
        rf'name = "icon{n}"\n'
        rf'.*?)(?=^\[\[component\]\]|\Z)'
    )

    def update_component(match):

        block = match.group(1).rstrip()

        if re.search(r"(?m)^vscope =", block):

            block = re.sub(
                r"(?m)^vscope = .*",
                "vscope = 1",
                block
            )

        else:

            block += "\nvscope = 1"

        return block + "\n\n"

    page, count = re.subn(
        pattern,
        update_component,
        page
    )

    assert count == 1, n

    page = page.rstrip()

# Add global appearance parameters.

for i in range(1, 7):

    n = f"{i:02d}"

    page += f'''

[[component]]
name = "auto{n}"
type = "variable"
vscope = 1
sta = 0
val = {1 if i == 6 else 0}

[[component]]
name = "col{n}"
type = "variable"
vscope = 1
sta = 0
val = 1852'''

# Remove fixed icon assignments.
# Keep automatic state colors where enabled.

for i in range(1, 7):

    n = f"{i:02d}"

    pattern = (
        rf"(?m)^  icon{n}\.txt=.*\n"
        rf"  icon{n}\.pco=.*\n"
    )

    replacement = f'''  if(auto{n}.val==1&&nav{n}.val==10)
  {{
    icon{n}.pco=home.button07.pco
  }}else if(auto{n}.val==1&&nav{n}.val==11)
  {{
    icon{n}.pco=home.button{n}.pco
  }}else
  {{
    icon{n}.pco=col{n}.val
  }}
'''

    events, count = re.subn(
        pattern,
        lambda _: replacement,
        events
    )

    assert count == 1, n

# Preserve familiar icons until Blueprint
# transfers the new configuration.

page += '''

[[component]]
name = "appearance_ok"
type = "variable"
vscope = 1
sta = 0
val = 0'''

fallback = ["  if(appearance_ok.val==0)", "  {"]

for i in range(1, 7):

    n = f"{i:02d}"
    old = "07" if i == 6 else n

    fallback.append(
        f"    icon{n}.txt=home.button{old}.txt"
    )

fallback.append("  }")

anchor = "  if(auto01.val==1&&nav01.val==10)"

assert events.count(anchor) == 1

events = events.replace(
    anchor,
    "\n".join(fallback) + "\n" + anchor,
    1
)

# Transfer appearance through existing ESPHome
# actions and the existing icon mapping.

anchor = "                          - alias: Temperatures appearance"

assert bp.count(anchor) == 1

lines = []

for i in range(1, 7):

    n = f"{i:02d}"

    lines += [
        f"                          - alias: H47E tile {n} appearance",
        "                            variables:",
        f"                              h47e_icon: !input h47e_tile{n}_icon",
        f"                              h47e_color: !input h47e_tile{n}_color",
        f"                              h47e_auto: !input h47e_tile{n}_auto_color",
        """                          - action: 'esphome.{{ action_prefix }}_component_text_list'""",
        "                            data:",
        "                              page: home_simple",
        f"                              id: icon{n}",
        "                              txt_list:",
        "                                - >-",
        """                                  {% set icon = h47e_icon.split("mdi:") | last if h47e_icon is string else "" %}""",
        """                                  {{ special_icons[icon] if icon in special_icons""",
        """                                    else ("%c" | format(57344 + all_icon_names[:all_icon_names.find("," ~ icon ~ ",")].count(",")))""",
        """                                    if icon and ("," ~ icon ~ ",") in all_icon_names""",
        """                                    else "\\uE299" }}""",
        "                            continue_on_error: true",
        "                          - *delay_boot",
        """                          - action: 'esphome.{{ action_prefix }}_component_val'""",
        "                            data:",
        "                              page: home_simple",
        f"                              id: col{n}",
        """                              val: '{{ ((h47e_color[0] // 8) * 2048) + ((h47e_color[1] // 4) * 32) + (h47e_color[2] // 8) }}'""",
        "                            continue_on_error: true",
        "                          - *delay_boot",
        """                          - action: 'esphome.{{ action_prefix }}_component_val'""",
        "                            data:",
        "                              page: home_simple",
        f"                              id: auto{n}",
        """                              val: '{{ 1 if h47e_auto else 0 }}'""",
        "                            continue_on_error: true",
        "                          - *delay_boot"
    ]

lines += [
    """                          - action: 'esphome.{{ action_prefix }}_component_val'""",
    "                            data:",
    "                              page: home_simple",
    "                              id: appearance_ok",
    "                              val: 1",
    "                            continue_on_error: true",
    "                          - *delay_boot"
]

bp = bp.replace(
    anchor,
    "\n".join(lines) + "\n" + anchor,
    1
)

bp = bp.replace("9.0.3", "9.0.4", 2)

# Validate before saving.

yaml.compose(bp)
tomllib.loads(page)

PAGE.write_text(page.rstrip() + "\n")
EVENTS.write_text(events.rstrip() + "\n")
BLUEPRINT.write_text(bp.rstrip() + "\n")

print("OK: Six independent icons")
print("OK: Six independent colors")
print("OK: Automatic state colors")
print("OK: Original component IDs preserved")
print("OK: YAML and TOML syntax")
print("OK: H47E 9.0.4")
