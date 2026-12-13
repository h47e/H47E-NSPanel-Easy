#!/usr/bin/env python3

from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

s = file.read_text(encoding="utf-8")
original = s

changes = {
    'label: 72px': 'label: 60px',
    'label: "72px (по умолчанию)"':
        'label: "60px (по умолчанию)"',
    'label: 188px': 'label: 152px'
}

for old, new in changes.items():

    count = s.count(old)

    assert count > 0, old

    s = s.replace(old, new)

    print(f"OK: {old} -> {new}: {count}")

# Current Blueprint version is 9.0.5.
# Version 9.0.6 added ESPHome diagnostics only.

assert s.count("9.0.5") >= 2

s = s.replace("9.0.5", "9.0.7", 2)

assert s.split("\nmode:", 1)[1] == \
       original.split("\nmode:", 1)[1]

yaml.compose(s)

file.write_text(s, encoding="utf-8")

print("OK: YAML syntax")
print("OK: Automation logic unchanged")
print("OK: H47E 9.0.7")
