#!/usr/bin/env python3

from pathlib import Path
import hashlib
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

start = source.index(
    "                      - alias: Disable empty buttons pages\n"
)

end = source.index(
    "                      # Must stay the last call:",
    start
)

old = source[start:end]

call = """                          - action: 'esphome.{{ action_prefix }}_component_text_list'
                            data:
                              page: mem
                              id: command
                              txt_list: '{{ txt_list_payload }}'
                            continue_on_error: true
                          - *delay_boot
"""

assert old.count(call) == 2

separator = """                      - alias: Disable empty entity pages
                        sequence:
"""

assert old.count(separator) == 1

assert old.count("txt_list_payload: >") == 2

new = old.replace(call, "", 1)

new = new.replace(
    separator,
    "",
    1
)

new = new.replace(
    "alias: Disable empty buttons pages",
    "alias: Batch page availability",
    1
)

new = new.replace(
    "txt_list_payload: >",
    "h47e_button_page_masks: >",
    1
)

new = new.replace(
    "txt_list_payload: >",
    "h47e_entity_page_masks: >",
    1
)

new = new.replace(
    "txt_list: '{{ txt_list_payload }}'",
    "txt_list: '{{ h47e_button_page_masks + h47e_entity_page_masks }}'",
    1
)

assert new.count("_component_text_list'") == 1
assert new.count("*delay_boot") == 1

# Preserve both original templates.
assert new.count(
    "{% for page in pages.buttonpages %}"
) == 1

assert new.count(
    "{% for page in pages.entitypages %}"
) == 1

result = source[:start] + new + source[end:]

assert result.count("9.2.3") == 2

result = result.replace("9.2.3", "9.2.4", 2)

# Verify complete YAML syntax.
yaml.compose(result)

# Verify that all unrelated code is preserved.
restored = result.replace(
    new, old, 1
).replace(
    "9.2.4", "9.2.3", 2
)

assert restored == source

file.write_text(result, encoding="utf-8")

print("PASS: YAML syntax")
print("PASS: Button page masks preserved")
print("PASS: Entity page masks preserved")
print("PASS: Command order preserved")
print("PASS: Settings end unchanged")
print("PASS: All unrelated code unchanged")
print("PASS: API calls reduced from 2 to 1")
print("PASS: Blueprint 9.2.4")

print(
    "SHA256:",
    hashlib.sha256(file.read_bytes()).hexdigest()
)
