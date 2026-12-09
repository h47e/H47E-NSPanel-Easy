#!/usr/bin/env python3

from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]

SRC = ROOT / "hmi/src/nspanel_landscape/pages"

PAGE = SRC / "home_simple.page.toml"
EVENTS = SRC / "home_simple.nx"
BLUEPRINT = ROOT / "nspanel_easy_blueprint.yaml"

page = PAGE.read_text().rstrip()
events = EVENTS.read_text()
bp = BLUEPRINT.read_text()

assert "h47e_tile01_page:" not in bp
assert 'name = "nav01"' not in page

defaults = [4, 1, 2, 3, 5, 10]

options = [
    (0, "Скрыть плитку"),
    (1, "Страница устройств 1"),
    (2, "Страница устройств 2"),
    (3, "Страница устройств 3"),
    (4, "Страница устройств 4"),
    (5, "Страница датчиков 1"),
    (6, "Страница датчиков 2"),
    (7, "Страница датчиков 3"),
    (8, "Страница датчиков 4"),
    (9, "Прогноз погоды"),
    (10, "Охрана"),
    (11, "Пользовательская кнопка")
]

# Add navigation inputs to Blueprint.

for i, default in enumerate(defaults, 1):

    n = f"{i:02d}"

    anchor = f"        h47e_tile{n}_name:"

    assert bp.count(anchor) == 1

    block = f'''
        h47e_tile{n}_page:
          name: "Плитка {i} — действие"
          description: "Выберите назначение плитки."
          default: "{default}"
          selector:
            select:
              multiple: false
              options:
'''

    for value, label in options:
        block += (
            f'                - label: "{label}"\n'
            f'                  value: "{value}"\n'
        )

    bp = bp.replace(
        anchor,
        block.lstrip("\n") + "\n" + anchor,
        1
    )

# Send selected navigation values during setup.

anchor = "                          - alias: Temperatures appearance"

assert bp.count(anchor) == 1

block = ""

for i in range(1, 7):

    n = f"{i:02d}"

    block += f'''                          - alias: H47E tile {n} navigation
                            action: 'esphome.{{{{ action_prefix }}}}_component_val'
                            data:
                              page: home_simple
                              id: nav{n}
                              val: !input h47e_tile{n}_page
                            continue_on_error: true
                          - *delay_boot
'''

bp = bp.replace(anchor, block + anchor, 1)

# Add global numeric variables.
# Append only: existing component IDs stay unchanged.

for i, default in enumerate(defaults, 1):

    page += f'''

[[component]]
name = "nav{i:02d}"
type = "variable"
vscope = 1
sta = 0
val = {default}'''

# Replace fixed navigation events.

for i in range(1, 7):

    n = f"{i:02d}"

    down = f'''on hot{n}.down:
  click_timer.en=0
  short_click_tm.en=0
  click_comp.txt=""
  if(nav{n}.val==10)
  {{
    click_comp.txt="button07"
    click_timer.en=1
  }}else if(nav{n}.val==11)
  {{
    click_comp.txt="button{n}"
    click_timer.en=1
  }}
'''

    up = f'''on hot{n}.up:
  click_timer.en=0
  short_click_tm.en=0
  if(api==1)
  {{
    if(nav{n}.val==10||nav{n}.val==11)
    {{
      short_click_tm.en=1
    }}else
    {{
      click_comp.txt=""
'''

    for value in range(1, 9):

        if value <= 4:
            target = f"buttonpage{value:02d}"
        else:
            target = f"entitypage{value-4:02d}"

        up += f'''      if(nav{n}.val=={value}&&is_{target}>=1)
      {{
        page {target}
      }}
'''

    up += f'''      if(nav{n}.val==9)
      {{
        page weather01
      }}
    }}
  }}else
  {{
    click_comp.txt=""
    call report_api_unavailable
  }}
'''

    for event, replacement in [
        ("down", down),
        ("up", up)
    ]:

        pattern = (
            rf"(?ms)^on hot{n}\.{event}:\n"
            rf".*?(?=^on |\Z)"
        )

        events, count = re.subn(
            pattern,
            lambda _: replacement + "\n",
            events
        )

        assert count == 1, (n, event)

# Hide tiles selected as disabled.
# Update only when navigation visibility changes.

page += '''

[[component]]
name = "nav_visible"
type = "variable"
sta = 0
val = -1'''

visibility = ["  sys0=0"]

for i in range(1, 7):

    n = f"{i:02d}"

    visibility += [
        f"  if(nav{n}.val>0)",
        "  {",
        f"    sys0=sys0+{1 << (i-1)}",
        "  }"
    ]

visibility += [
    "  if(nav_visible.val!=sys0)",
    "  {",
    "    nav_visible.val=sys0"
]

for i in range(1, 7):

    n = f"{i:02d}"

    visibility += [
        f"    if(nav{n}.val==0)",
        "    {"
    ]

    for comp in ("tile", "icon", "name", "hot"):
        visibility.append(
            f"      vis {comp}{n},0"
        )

    visibility += ["    }else", "    {"]

    for comp in ("tile", "icon", "name", "hot"):
        visibility.append(
            f"      vis {comp}{n},1"
        )

    visibility += ["    }"]

visibility += ["  }"]

# Remove original visibility logic that forced
# all six tiles to remain visible.

start = events.index(
    "  if(vis_shown.val!=vis_home)"
)

end = events.index(
    "  chip_relay1.txt=",
    start
)

events = (
    events[:start]
    + "\n".join(visibility)
    + "\n"
    + events[end:]
)

# Reset visibility cache when entering home.

anchor = "  tm_sync.tim=50"

assert events.count(anchor) == 1

events = events.replace(
    anchor,
    "  nav_visible.val=-1\n" + anchor,
    1
)

# Update H47E release label only.

bp = bp.replace("9.0.2", "9.0.3", 2)

# Validate TOML before writing.

tomllib.loads(page)

PAGE.write_text(page.rstrip() + "\n")
EVENTS.write_text(events.rstrip() + "\n")
BLUEPRINT.write_text(bp.rstrip() + "\n")

print("OK: Six navigation selectors")
print("OK: Existing component IDs preserved")
print("OK: Original navigation defaults preserved")
print("OK: Tile visibility controls")
print("OK: H47E 9.0.3")
