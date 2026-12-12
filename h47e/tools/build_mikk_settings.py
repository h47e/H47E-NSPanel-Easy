#!/usr/bin/env python3

from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
FILE = ROOT / "nspanel_easy_blueprint.yaml"

s = FILE.read_text(encoding="utf-8")

assert "h47e_mikk_settings:" not in s
assert "H47E MIKK quick actions" in s

# Configuration section

section = '''
    h47e_mikk_settings:
      name: H47E — Сценарии освещения
      icon: mdi:lightbulb-group
      description: Настройка быстрых действий и подсветки порога.
      collapsed: true
      input:

        h47e_mikk_day:
          name: Дневное освещение
          description: Сценарий для кнопки «День».
          default: script.nspanel_mikk_day
          selector:
            entity:
              filter:
                - domain: script

        h47e_mikk_evening:
          name: Вечернее освещение
          description: Сценарий для кнопки «Вечер».
          default: script.nspanel_mikk_evening
          selector:
            entity:
              filter:
                - domain: script

        h47e_mikk_night:
          name: Ночное освещение
          description: Сценарий для кнопки «Ночь».
          default: script.nspanel_mikk_night
          selector:
            entity:
              filter:
                - domain: script

        h47e_mikk_off:
          name: Выключение освещения
          description: Сценарий для кнопки «Выкл.».
          default: script.nspanel_mikk_off
          selector:
            entity:
              filter:
                - domain: script

        h47e_mikk_door:
          name: Подсветка порога
          description: Независимый светильник возле входа.
          default: light.28d12726f876_light
          selector:
            entity:
              filter:
                - domain: light

        h47e_mikk_door_color_on:
          name: Порог — цвет при включении
          default: [107, 223, 197]
          selector:
            color_rgb: {}

        h47e_mikk_door_color_off:
          name: Порог — цвет при выключении
          default: [160, 175, 191]
          selector:
            color_rgb: {}

        h47e_mikk_door_color_unavailable:
          name: Порог — цвет при недоступности
          default: [255, 190, 90]
          selector:
            color_rgb: {}

'''

anchor = "    localization:"

assert s.count(anchor) == 1

s = s.replace(
    anchor,
    section + anchor,
    1
)

# Replace hard-coded quick action targets.
# Only modify the H47E click handler.

start = s.index(
    "                      - alias: H47E MIKK quick actions"
)

end = s.index(
    "                      - alias: Buttons pages",
    start
)

block = s[start:end]

targets = {
    "script.nspanel_mikk_day": "h47e_mikk_day",
    "script.nspanel_mikk_evening": "h47e_mikk_evening",
    "script.nspanel_mikk_night": "h47e_mikk_night",
    "script.nspanel_mikk_off": "h47e_mikk_off",
    "light.28d12726f876_light": "h47e_mikk_door"
}

for entity, parameter in targets.items():

    old = f"entity_id: {entity}"
    new = f"entity_id: !input {parameter}"

    assert block.count(old) == 1, old

    block = block.replace(old, new, 1)

s = s[:start] + block + s[end:]

# Track threshold lighting changes.

anchor = "triggers:\n"

assert s.count("\n" + anchor) == 1

trigger = '''
  - alias: H47E — Подсветка порога
    id: h47e_mikk_door_state
    trigger: state
    entity_id: !input h47e_mikk_door
    from: null

'''

s = s.replace(
    "\n" + anchor,
    "\n" + anchor + trigger,
    1
)

# Shared threshold status update.
# Existing ESPHome component_color service.

refresh = '''          - variables:
              h47e_door_entity: !input h47e_mikk_door
              h47e_door_on: !input h47e_mikk_door_color_on
              h47e_door_off: !input h47e_mikk_door_color_off
              h47e_door_unavailable: !input h47e_mikk_door_color_unavailable
          - action: 'esphome.{{ action_prefix }}_component_color'
            data:
              page: buttonpage04
              id: mikk_door
              color: >-
                {{
                  h47e_door_on
                  if is_state(h47e_door_entity, "on")
                  else h47e_door_off
                  if is_state(h47e_door_entity, "off")
                  else h47e_door_unavailable
                }}
            continue_on_error: true
'''

# Update when the lighting state changes.
# Only while the relevant page is visible.

anchor = '''  - alias: Main choices
    choose:
'''

assert s.count(anchor) == 1

branch = '''      - alias: H47E — Обновление подсветки порога
        conditions:
          - condition: trigger
            id: h47e_mikk_door_state
          - '{{ pages.current == "buttonpage04" }}'
        sequence: &h47e_mikk_door_refresh
''' + refresh

s = s.replace(
    anchor,
    anchor + branch + "\n",
    1
)

# Refresh whenever the user opens lighting page.

anchor = '''              - alias: Page changed
                conditions:
                  - '{{ nspanel_event.type == "page_changed" and nspanel_event.page is defined }}'
                sequence:
'''

assert s.count(anchor) == 1

page_refresh = '''                  - if:
                      - '{{ nspanel_event.page == "buttonpage04" }}'
                    then: *h47e_mikk_door_refresh
'''

s = s.replace(
    anchor,
    anchor + page_refresh,
    1
)

# Update H47E version, not upstream protocol.

assert s.count("9.0.4") >= 2

s = s.replace("9.0.4", "9.0.5", 2)

# Validate YAML.

yaml.compose(s)

FILE.write_text(
    s.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: Configurable lighting scripts")
print("OK: Configurable threshold light")
print("OK: Three threshold state colors")
print("OK: State change trigger")
print("OK: Page entry refresh")
print("OK: YAML syntax")
print("OK: H47E 9.0.5")
