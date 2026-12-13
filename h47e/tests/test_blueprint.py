"""Regression tests for H47E NSPanel Blueprint."""

import math
import sys
import unittest

from pathlib import Path
from collections import Counter
from jinja2.nativetypes import NativeEnvironment

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / ".github/scripts"))

from blueprint_metrics import (
    load_blueprint,
    collect_templates,
    AUTOMATION_SECTIONS,
)

FILE = ROOT / "nspanel_easy_blueprint.yaml"

_, BLUEPRINT = load_blueprint(FILE)

ENV = NativeEnvironment()

# Home Assistant-specific Jinja tests.
ENV.tests["list"] = lambda value: isinstance(value, list)


def is_number(value):
    try:
        return math.isfinite(float(value))
    except (ValueError, TypeError):
        return False


ENV.globals["is_number"] = is_number


def walk(node):
    if isinstance(node, dict):
        yield node

        for value in node.values():
            yield from walk(value)

    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def render(template, **context):
    return ENV.from_string(template).render(**context)


def find_payload(service, keys):
    matches = []

    for node in walk(BLUEPRINT["actions"]):
        action = node.get("action")
        data = node.get("data")

        if not isinstance(action, str):
            continue

        if not action.endswith("_" + service):
            continue

        if not isinstance(data, str):
            continue

        if all(f'"{key}"' in data for key in keys):
            matches.append(data)

    matches = list(dict.fromkeys(matches))

    if len(matches) != 1:
        raise AssertionError(
            f"{service}: expected one payload, "
            f"found {len(matches)}"
        )

    return matches[0]


class TestBlueprintMetrics(unittest.TestCase):

    def test_template_budget(self):
        templates = []

        for section in AUTOMATION_SECTIONS:
            if section in BLUEPRINT:
                collect_templates(
                    BLUEPRINT[section],
                    templates,
                )

        counts = Counter(templates)

        self.assertLessEqual(len(counts), 700)

        print(
            f"\nTemplates: {sum(counts.values())}, "
            f"distinct: {len(counts)}"
        )


class TestHomeFormatting(unittest.TestCase):

    def test_payload(self):
        template = find_payload(
            "component_val_batch",
            ["pages", "ids", "values"],
        )

        for count in range(9):
            items = [
                {
                    "id": f"value{i}_decimals",
                    "value": i % 4,
                }
                for i in range(count)
            ]

            with self.subTest(count=count):
                actual = render(
                    template,
                    repeat={"item": items},
                )

                expected = {
                    "pages": ["mem"] * count,
                    "ids": [x["id"] for x in items],
                    "values": [x["value"] for x in items],
                }

                self.assertEqual(actual, expected)


class TestButtonPages(unittest.TestCase):

    def test_payload(self):
        fields = [
            "pages",
            "page_labels",
            "lengths",
            "labels",
            "state_values",
            "confirms",
        ]

        template = find_payload(
            "buttons_setup_batch",
            fields + ["icon_font", "temperature_unit"],
        )

        for count in range(1, 9):
            for font in [0, 8, 12, "invalid", None]:
                for unit in ["°C", "°F"]:

                    payload = {
                        "pages": [
                            f"buttonpage{i:02d}"
                            for i in range(1, count + 1)
                        ],
                        "page_labels": ["Кухня"] * count,
                        "lengths": [1] * count,
                        "labels": ["Свет"] * count,
                        "state_values": [0, 1] * count,
                        "confirms": [False] * count,
                    }

                    with self.subTest(
                        count=count,
                        font=font,
                        unit=unit,
                    ):
                        actual = render(
                            template,
                            h47e_button_payload=payload,
                            button_pages_icon_size=font,
                            button_pages_temperature_unit=unit,
                        )

                        expected = {
                            **payload,
                            "icon_font": (
                                font if is_number(font) else 8
                            ),
                            "temperature_unit": unit,
                        }

                        self.assertEqual(actual, expected)


class TestHomeAppearance(unittest.TestCase):

    def test_color_payload(self):
        template = find_payload(
            "component_color_batch",
            ["pages", "ids", "colors"],
        )

        for count in range(9):
            ids = [
                f"value{i:02d}_icon"
                for i in range(count)
            ]

            colors = [107, 223, 197] * count

            with self.subTest(count=count):
                actual = render(
                    template,
                    h47e_home_appearance={
                        "color_ids": ids,
                        "colors": colors,
                    },
                )

                self.assertEqual(
                    actual,
                    {
                        "pages": ["home"] * count,
                        "ids": ids,
                        "colors": colors,
                    },
                )

    def test_icon_payload(self):
        template = find_payload(
            "component_text_batch",
            ["pages", "ids", "lengths", "texts"],
        )

        for count in range(5):
            ids = [
                f"value{i:02d}_icon"
                for i in range(count)
            ]

            glyphs = [
                chr(57344 + i)
                for i in range(count)
            ]

            with self.subTest(count=count):
                actual = render(
                    template,
                    h47e_home_appearance={
                        "text_pages": ["home"] * count,
                        "text_ids": ids,
                        "texts": glyphs,
                    },
                )

                self.assertEqual(
                    actual,
                    {
                        "pages": ["home"] * count,
                        "ids": ids,
                        "lengths": [1] * count,
                        "texts": glyphs,
                    },
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
