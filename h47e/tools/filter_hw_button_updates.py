#!/usr/bin/env python3

from pathlib import Path
import re
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")
result = source

triggers = {
    "left_button_state": "left_button_entity",
    "left_button_alt_state": "left_button_state_entity",
    "right_button_state": "right_button_entity",
    "right_button_alt_state": "right_button_state_entity",
}

for trigger_id, entity_input in triggers.items():

    pattern = (
        rf"(?m)^( +)id: {trigger_id}\n"
        rf"\1trigger: state\n"
        rf"\1entity_id: !input {entity_input}$"
    )

    def patch(match):
        return (
            match.group(0)
            + "\n"
            + match.group(1)
            + "from: null"
        )

    result, count = re.subn(
        pattern,
        patch,
        result
    )

    assert count == 1, (
        f"Unexpected trigger count: "
        f"{trigger_id}: {count}"
    )

    print(f"OK: {trigger_id}")

assert result.count("9.1.9") == 2

result = result.replace(
    "9.1.9",
    "9.2.0",
    2
)

# Validate YAML syntax.

yaml.compose(result)

# Verify that reversing the four changes
# produces the original file exactly.

restored = result

for trigger_id, entity_input in triggers.items():

    pattern = (
        rf"(?m)^( +)id: {trigger_id}\n"
        rf"\1trigger: state\n"
        rf"\1entity_id: !input {entity_input}"
        rf"\n\1from: null$"
    )

    restored, count = re.subn(
        pattern,
        lambda m: m.group(0).rsplit("\n", 1)[0],
        restored
    )

    assert count == 1

restored = restored.replace(
    "9.2.0",
    "9.1.9",
    2
)

assert restored == source

file.write_text(
    result,
    encoding="utf-8"
)

print("OK: Four state-only triggers")
print("OK: Attribute-only events filtered")
print("OK: Hardware button actions unchanged")
print("OK: All other code preserved")
print("OK: YAML validated")
print("OK: H47E 9.2.0")
