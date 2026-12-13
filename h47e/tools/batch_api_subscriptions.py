#!/usr/bin/env python3

from pathlib import Path
from textwrap import dedent, indent
from jinja2.nativetypes import NativeEnvironment
import hashlib
import re
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

# Optional batch mode, disabled by default.

input_anchor = "        delay_boot:\n"

assert source.count(input_anchor) == 1

input_block = """        h47e_batch_subscriptions:
          name: "Пакетная передача подписок ESPHome"
          description: "Экспериментальный режим. Требуется прошивка с сервисом api_subscribe_batch. Для старых прошивок оставьте выключенным."
          default: false
          selector:
            boolean: {}
"""

# Locate the original subscription loop.

anchor = source.index(
    "                            alias: Push API subscriptions"
)

start = source.index(
    "                              - repeat:\n",
    anchor
)

end = source.index(
    "                              - action: 'esphome.{{ action_prefix }}_api_subscribe_end'",
    start
)

old = source[start:end]

assert old.count("_api_subscribe'") == 1
assert old.count("*delay_default") == 1

batch = """
- variables:
    h47e_batch_enabled: !input h47e_batch_subscriptions
- alias: Select subscription transport
  if: '{{ h47e_batch_enabled }}'
  then:
    - variables:
        h47e_batch_rows: >-
          {%- set ns = namespace(rows=[]) -%}
          {%- for binding in api_subscriptions -%}
            {%- if binding.entity.split(".") | count == 2 -%}
              {%- set entity_id = binding.entity -%}
              {%- set custom_color =
                binding.icon_color_rgb is defined and
                binding.icon_color_rgb is list and
                binding.icon_color_rgb | count == 3 -%}
              {%- set color_on =
                binding.icon_color_rgb if custom_color
                else nextion.color.on -%}
              {%- set color_off =
                binding.icon_color_rgb if custom_color
                else nextion.color.off -%}
              {%- set override = binding.icon
                if binding.icon is defined and
                binding.icon is string and
                binding.icon is match "mdi:"
                else "" -%}
              {%- set icon_attr =
                state_attr(entity_id, "icon") -%}
              {%- set attribute_icon = icon_attr
                if icon_attr is string and
                icon_attr is match "mdi:" and
                entity_id.split(".")[0] not in
                ["alarm_control_panel", "climate",
                 "cover", "lock", "water_heater"]
                else "" -%}
              {%- set override_known = override and
                (override[4:] in special_icons or
                ("," ~ override[4:] ~ ",") in all_icon_names) -%}
              {%- set icon_name =
                override if override_known
                else attribute_icon -%}
              {%- set text = [
                binding.page | string,
                binding.component | string,
                entity_id | string,
                state_attr(entity_id, "device_class")
                  | default("", true) | string,
                binding.attribute
                  | default("", true) | string,
                "",
                "",
                icon_name | string
              ] -%}
              {%- set values =
                (color_on | map("int") | list) +
                (color_off | map("int") | list) +
                [1 if binding.inverted
                  | default(false) | bool else 0] -%}
              {%- set ns.rows = ns.rows + [
                {"text": text, "values": values}
              ] -%}
            {%- endif -%}
          {%- endfor -%}
          {{ ns.rows }}
    - repeat:
        for_each: '{{ h47e_batch_rows | batch(8) | list }}'
        sequence:
          - action: 'esphome.{{ action_prefix }}_api_subscribe_batch'
            data:
              push_id: '{{ push_id }}'
              binding_text: >-
                {{ repeat.item | map(attribute="text")
                   | sum(start=[]) }}
              binding_values: >-
                {{ repeat.item | map(attribute="values")
                   | sum(start=[]) }}
            continue_on_error: true
          - *delay_default
  else:
""".lstrip("\n")

new = indent(batch, " " * 30)
new += indent(old.rstrip() + "\n", " " * 4)
new += "\n"

result = source[:start] + new + source[end:]

result = result.replace(
    input_anchor,
    input_block + input_anchor,
    1
)

assert result.count("9.2.4") == 2
result = result.replace("9.2.4", "9.2.5", 2)

# Complete Blueprint syntax check.

yaml.compose(result)

# Verify that all unrelated source is preserved.

restored = result.replace(
    new, old, 1
).replace(
    input_block, "", 1
).replace(
    "9.2.5", "9.2.4", 2
)

assert restored == source

# Verify legacy loop is unchanged.

def parse_fragment(s):
    return yaml.safe_load(
        dedent(s)
        .replace("*delay_default", "{delay: 0.01}")
        .replace("!input h47e_batch_subscriptions", "false")
    )

original = parse_fragment(old)
modified = parse_fragment(new)

transport = modified[1]

assert transport["else"] == original

# Extract and render the new templates.

template_rows = transport["then"][0]["variables"]["h47e_batch_rows"]
repeat = transport["then"][1]["repeat"]
data = repeat["sequence"][0]["data"]

env = NativeEnvironment()

# Home Assistant custom Jinja2 tests.
env.tests["list"] = lambda value: isinstance(value, list)

env.tests["match"] = lambda value, pattern: bool(
    re.match(pattern, value)
)

env.filters["bool"] = bool

def state_attr(entity, attribute):
    return {
        "device_class": "temperature",
        "icon": "mdi:thermometer"
    }.get(attribute)

env.globals["state_attr"] = state_attr

def render(template, **context):
    return env.from_string(template).render(**context)

for count in (0, 1, 7, 8, 9, 20, 128):

    subscriptions = [
        {
            "page": "home",
            "component": f"test{i}",
            "entity": f"sensor.example_{i}",
            "icon_color_rgb": [1, 128, 255],
            "inverted": i % 2 == 0
        }
        for i in range(count)
    ]

    rows = render(
        template_rows,
        api_subscriptions=subscriptions,
        special_icons={},
        all_icon_names=",thermometer,",
        nextion={
            "color": {
                "on": [255, 255, 255],
                "off": [0, 0, 0]
            }
        }
    )

    assert isinstance(rows, list)
    assert len(rows) == count

    chunks = render(
        repeat["for_each"],
        h47e_batch_rows=rows
    )

    assert len(chunks) == (count + 7) // 8

    for chunk in chunks:

        assert 1 <= len(chunk) <= 8

        texts = render(
            data["binding_text"],
            repeat={"item": chunk}
        )

        values = render(
            data["binding_values"],
            repeat={"item": chunk}
        )

        assert len(texts) == len(chunk) * 8
        assert len(values) == len(chunk) * 7

        for i, row in enumerate(chunk):
            assert texts[i * 8:(i + 1) * 8] == row["text"]
            assert values[i * 7:(i + 1) * 7] == row["values"]

        assert all(isinstance(v, str) for v in texts)
        assert all(isinstance(v, int) for v in values)

    for i, row in enumerate(rows):
        assert row["text"][2] == f"sensor.example_{i}"
        assert row["text"][7] == "mdi:thermometer"
        assert row["values"] == [
            1, 128, 255,
            1, 128, 255,
            int(i % 2 == 0)
        ]

    print(f"PASS: {count} subscriptions")

# Write only after successful checks.

file.write_text(result, encoding="utf-8")

print("PASS: YAML syntax")
print("PASS: Legacy subscription loop preserved")
print("PASS: Batch size limited to 8")
print("PASS: End marker unchanged")
print("PASS: All unrelated code unchanged")
print("PASS: Blueprint 9.2.5")

print(
    "SHA256:",
    hashlib.sha256(file.read_bytes()).hexdigest()
)
