#!/usr/bin/env python3

from pathlib import Path
import re
import yaml
from jinja2 import Environment

root = Path(__file__).resolve().parents[2]
file = root / "nspanel_easy_blueprint.yaml"

source = file.read_text(encoding="utf-8")

# Check all supported entity detail pages.

page_list = re.search(
    r"(?m)^    detailed_entity:\n"
    r"((?:      - \w+\n)+)",
    source
)

assert page_list is not None

detail_pages = re.findall(
    r"- (\w+)",
    page_list.group(1)
)

loop_start = source.index(
    "- alias: Entity details pages"
)

values_start = source.index(
    "- alias: Page values",
    loop_start
)

detail_handlers = re.findall(
    r"current_page_from_sensor == pages\.(\w+) and",
    source[loop_start:values_start]
)

assert set(detail_pages) == set(detail_handlers)
assert len(detail_pages) == 12

# Skip the entity detail loop on ordinary pages.

old_dispatch = (
    " " * 18 + "- variables:\n"
    + " " * 22
    + "entity_details_pages_max_refreshes: "
    + "!input entity_details_pages_max_refreshes"
)

dispatch_condition = (
    "nspanel_event.page in pages.detailed_entity"
)

new_dispatch = (
    " " * 18 +
    "- alias: H47E skip unused detail page processing\n"
    + " " * 20 +
    "condition: template\n"
    + " " * 20 +
    "value_template: '{{ " +
    dispatch_condition +
    " }}'\n\n"
    + old_dispatch
)

assert source.count(old_dispatch) == 1

result = source.replace(
    old_dispatch,
    new_dispatch,
    1
)

# Additional page values are needed only
# on the first pass of climate or water heater.

old_values = (
    " " * 24 + "- alias: Page values\n"
    + " " * 26 + "sequence:\n"
)

values_condition = (
    "repeat.index == 1 and "
    "current_page_from_sensor in "
    "[pages.climate, pages.water_heater]"
)

new_values = (
    " " * 24 + "- alias: Page values\n"
    + " " * 26 +
    "if: '{{ " + values_condition + " }}'\n"
    + " " * 26 + "then:\n"
)

assert result.count(old_values) == 1

result = result.replace(
    old_values,
    new_values,
    1
)

# Update H47E version only.

assert result.count("9.2.0") == 2

result = result.replace(
    "9.2.0",
    "9.2.1",
    2
)

# Validate YAML.

yaml.compose(result)

# Verify that all other code is unchanged.

restored = result.replace(
    new_dispatch,
    old_dispatch,
    1
).replace(
    new_values,
    old_values,
    1
).replace(
    "9.2.1",
    "9.2.0",
    2
)

assert restored == source

# Test page dispatch conditions.

env = Environment()

dispatch_test = env.compile_expression(
    dispatch_condition
)

values_test = env.compile_expression(
    values_condition
)

pages = {
    "detailed_entity": detail_pages,
    "climate": "climate",
    "water_heater": "water_heater"
}

ordinary_pages = [
    "home",
    "home_simple",
    "graph",
    "utilities",
    "settings",
    "screensaver",
    "qrcode",
    "notification",
    "popup_select",
]

ordinary_pages += [
    f"buttonpage{i:02d}"
    for i in range(1, 5)
]

ordinary_pages += [
    f"entitypage{i:02d}"
    for i in range(1, 5)
]

ordinary_pages += [
    f"weather{i:02d}"
    for i in range(1, 6)
]

for page in detail_pages:
    assert dispatch_test(
        nspanel_event={"page": page},
        pages=pages
    ) is True

for page in ordinary_pages:
    assert dispatch_test(
        nspanel_event={"page": page},
        pages=pages
    ) is False

checks = 0

for page in detail_pages + ordinary_pages:
    for index in (1, 2, 3):

        expected = (
            index == 1 and
            page in ("climate", "water_heater")
        )

        actual = values_test(
            repeat={"index": index},
            current_page_from_sensor=page,
            pages=pages
        )

        assert actual == expected
        checks += 1

file.write_text(
    result,
    encoding="utf-8"
)

print(f"OK: {len(detail_pages)} detail pages preserved")
print(f"OK: {len(ordinary_pages)} ordinary pages optimized")
print(f"OK: {checks} page value checks passed")
print("OK: Unused detail processing skipped")
print("OK: Repeated value preparation skipped")
print("OK: All API calls preserved")
print("OK: All delays preserved")
print("OK: All other code preserved")
print("OK: YAML validated")
print("OK: H47E 9.2.1")
