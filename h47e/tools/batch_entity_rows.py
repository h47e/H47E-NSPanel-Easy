#!/usr/bin/env python3

from pathlib import Path
from textwrap import dedent, indent
from jinja2 import Environment
from itertools import product
import json
import re
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

# Locate the entity row renderer.

marker = re.search(
    r"(?m)^( +)- alias: Entities pages - Constructor$",
    source
)

assert marker is not None

start = marker.start()
end = source.index("\n\n", start)

padding = marker.group(1)
old = source[start:end]
block = dedent(old)

assert block.count("_component_text_list'") == 2
assert block.count("*delay_default") == 2

separator = "- alias: Entities pages - Values (with icons)\n"

assert block.count(separator) == 1

constructor, values = block.split(separator, 1)
values = separator + values

# Preserve the original value template and YAML anchor.

anchor = "        txt_list: &value_with_unit_and_translations"

anchor_start = values.index(anchor)

anchor_end = values.index(
    "      continue_on_error: true",
    anchor_start
)

original_template = values[anchor_start:anchor_end]

value_variable = dedent(original_template).replace(
    "txt_list:",
    "h47e_row_value:",
    1
)

variables = (
    "- variables:\n"
    + indent(value_variable, " " * 4)
)

condition = (
    "page_constructor and entity_id_valid and "
    "entity_has_value and "
    "(h47e_row_value[0] | string) not in "
    "['_{_unavailable_}_', "
    "'_{_unknown_}_', '_{_no_name_}_']"
)

variables += (
    "- variables:\n"
    "    h47e_row_batched: >-\n"
    "      {{ " + condition + " }}\n"
)

# Add the value as the third command in the constructor.

packet_command = """          - >-
            {%- if h47e_row_batched -%}
              {{ repeat.item.page ~ '.' ~ repeat.item.component ~ '.txt=' ~
                 (h47e_row_value[0] | string | to_json(ensure_ascii=False)) }}
            {%- endif -%}
"""

packet_marker = "      continue_on_error: true\n"

assert constructor.count(packet_marker) == 1

constructor = constructor.replace(
    packet_marker,
    packet_command + packet_marker,
    1
)

# Keep the normal ESPHome value action as fallback.
# It handles translated unavailable/unknown messages.

values = values.replace(
    original_template,
    "        txt_list: *value_with_unit_and_translations\n",
    1
)

values = values.replace(
    "  sequence:\n",
    "  if: '{{ not h47e_row_batched }}'\n"
    "  then:\n",
    1
)

new = variables + constructor + values

# Validate the actual generated YAML block.

# Resolve the external delay alias for isolated validation.
# The real delay definition remains in the Blueprint.
steps = yaml.safe_load(
    "- &delay_default {delay: 0}\\n".replace("\\n", "\n") + new
)[1:]

assert len(steps) == 4

assert (
    steps[0]["variables"]["h47e_row_value"]
    == steps[3]["then"][0]["data"]["txt_list"]
)

packet = steps[2]["then"][0]["data"]["txt_list"]

assert len(packet) == 3

# Test the generated packet template.

env = Environment()

env.filters["to_json"] = json.dumps

condition_test = env.compile_expression(condition)
command_test = env.from_string(packet[2])

checks = 0

samples = [
    "23.5 °C",
    "45 %",
    "0",
    "Включено",
    'Текст "в кавычках"',
    r"Test\value",
    "_{_unavailable_}_",
    "_{_unknown_}_",
    "_{_no_name_}_",
]

sentinels = set(samples[-3:])

for constructor_flag, valid, available, value in product(
    (True, False),
    (True, False),
    (True, False),
    samples
):

    expected = (
        constructor_flag
        and valid
        and available
        and value not in sentinels
    )

    actual = condition_test(
        page_constructor=constructor_flag,
        entity_id_valid=valid,
        entity_has_value=available,
        h47e_row_value=[value]
    )

    assert actual == expected

    for page in range(1, 5):
        for slot in range(1, 9):

            page_name = f"entitypage{page:02d}"
            component = f"value{slot:02d}"

            command = command_test.render(
                h47e_row_batched=actual,
                h47e_row_value=[value],
                repeat={
                    "item": {
                        "page": page_name,
                        "component": component
                    }
                }
            )

            if expected:

                prefix = (
                    f"{page_name}.{component}.txt="
                )

                assert command.startswith(prefix)
                assert json.loads(command[len(prefix):]) == value

            else:
                assert command == ""

            checks += 1

new_block = indent(new, padding)

result = source[:start] + new_block + source[end:]

assert result.endswith(source[end:])
assert result.count("9.2.1") == 2

result = result.replace(
    "9.2.1",
    "9.2.2",
    2
)

# Preserve shared value template references.

assert result.count(
    "&value_with_unit_and_translations"
) == 1

assert result.count(
    "*value_with_unit_and_translations"
) == source.count(
    "*value_with_unit_and_translations"
) + 1

# Validate the complete Blueprint.

yaml.compose(result)

restored = result.replace(
    new_block,
    old,
    1
).replace(
    "9.2.2",
    "9.2.1",
    2
)

assert restored == source

file.write_text(
    result,
    encoding="utf-8"
)

print(f"OK: {checks} packet checks passed")
print("OK: 4 entity pages supported")
print("OK: 8 rows per page supported")
print("OK: Original value template preserved")
print("OK: Unavailable translation preserved")
print("OK: Live value updates preserved")
print("OK: Three commands in constructor packet")
print("OK: All other code preserved")
print("OK: YAML validated")
print("OK: H47E 9.2.2")
