#!/usr/bin/env python3

from pathlib import Path
from itertools import product
from textwrap import dedent
from jinja2 import Environment
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

# Expose the configured button entities
# before the automation conditions.

old_variables = (
    "\nvariables:\n"
    "  # Blueprint version"
)

new_variables = dedent("""
variables:
  h47e_hw_indicator_inputs:
    left:
      entity: !input left_button_entity
      state_entity: !input left_button_state_entity
    right:
      entity: !input right_button_entity
      state_entity: !input right_button_state_entity
  # Blueprint version""")

assert source.count(old_variables) == 1
assert "h47e_hw_indicator_inputs" not in source

result = source.replace(
    old_variables,
    new_variables,
    1
)

# Skip duplicate alternate triggers.

expression = dedent("""
    {% set side = {
      'left_button_alt_state': 'left',
      'right_button_alt_state': 'right'
    }.get(trigger.id | default('')) %}
    {% if side is none %}
      true
    {% else %}
      {% set button = h47e_hw_indicator_inputs[side] %}
      {{
        not (
          button.state_entity is string and
          button.state_entity | length > 0 and
          button.state_entity == button.entity
        )
      }}
    {% endif %}
""").strip()

old_condition = "\nconditions:\n"

new_condition = (
    "\nconditions:\n"
    "  - alias: H47E skip duplicate hardware indicator updates\n"
    "    condition: template\n"
    "    value_template: >-\n"
    + "\n".join(
        "      " + line
        for line in expression.splitlines()
    )
    + "\n"
)

assert result.count(old_condition) == 1

result = result.replace(
    old_condition,
    new_condition,
    1
)

assert result.count("9.2.2") == 2

result = result.replace(
    "9.2.2",
    "9.2.3",
    2
)

# Validate the complete Blueprint.

document = yaml.compose(result)

# Verify that all other code is unchanged.

restored = result.replace(
    new_variables,
    old_variables,
    1
).replace(
    new_condition,
    old_condition,
    1
).replace(
    "9.2.3",
    "9.2.2",
    2
)

assert restored == source

# Test the new condition across different
# button configurations.

env = Environment()
template = env.from_string(expression)

entities = [
    None,
    [],
    "",
    "light.group_a",
    "light.group_b"
]

triggers = [
    "left_button_state",
    "left_button_alt_state",
    "right_button_state",
    "right_button_alt_state",
    "nspanel_event",
    "automation_reloaded"
]

checks = 0

for left, left_alt, right, right_alt in product(
    entities, repeat=4
):

    inputs = {
        "left": {
            "entity": left,
            "state_entity": left_alt
        },
        "right": {
            "entity": right,
            "state_entity": right_alt
        }
    }

    for trigger in triggers:

        expected = True

        if trigger == "left_button_alt_state":
            expected = not (
                isinstance(left_alt, str)
                and bool(left_alt)
                and left_alt == left
            )

        if trigger == "right_button_alt_state":
            expected = not (
                isinstance(right_alt, str)
                and bool(right_alt)
                and right_alt == right
            )

        rendered = template.render(
            trigger={"id": trigger},
            h47e_hw_indicator_inputs=inputs
        ).strip().lower()

        assert rendered in ("true", "false")

        actual = rendered == "true"

        assert actual == expected, (
            trigger, inputs, rendered
        )

        checks += 1

assert checks == 3750

file.write_text(
    result,
    encoding="utf-8"
)

print(f"OK: {checks} condition checks passed")
print("OK: Duplicate indicator updates filtered")
print("OK: Separate indicator entities preserved")
print("OK: Empty inputs supported")
print("OK: Physical button actions unchanged")
print("OK: All delays preserved")
print("OK: All other code preserved")
print("OK: YAML validated")
print("OK: H47E 9.2.3")
