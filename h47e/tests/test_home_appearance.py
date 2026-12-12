"""Regression tests for home appearance planning."""

import re
import copy
import unittest

from test_blueprint import BLUEPRINT, ENV, walk, render


ENV.filters["bool"] = bool

ENV.tests["match"] = (
    lambda value, pattern: re.match(pattern, value) is not None
)

DEFAULT_COLOR = [200, 204, 200]

SPECIAL_ICONS = {
    "water-percent": chr(0xE58D),
}

ALL_ICONS = ",bed,teddy-bear,shower-head,"


def find_unique(values, name):
    if len(values) != 1:
        raise AssertionError(
            f"{name}: expected one match, got {len(values)}"
        )

    return values[0]


PLANNER = find_unique(
    list(dict.fromkeys(
        node["variables"]["h47e_home_appearance"]
        for node in walk(BLUEPRINT["actions"])
        if isinstance(node.get("variables"), dict)
        and "h47e_home_appearance" in node["variables"]
    )),
    "Home appearance planner",
)

BLOCK = find_unique(
    [
        node
        for node in walk(BLUEPRINT["actions"])
        if node.get("alias")
        == "Batch appearance - Home values 01 - 04"
    ],
    "Home appearance block",
)


def make_item(index, **changes):
    item = {
        "entity": f"sensor.test_{index}",
        "component": f"value{index:02d}",
        "page": "home",
        "label_color_rgb": [237, 243, 248],
        "icon_color_rgb": [107, 223, 197],
        "icon": "mdi:water-percent",
    }

    item.update(changes)

    return item


def plan(items):
    result = render(
        PLANNER,
        home_page={"entity_value": items},
        default_color=DEFAULT_COLOR,
        special_icons=SPECIAL_ICONS,
        all_icon_names=ALL_ICONS,
    )

    if not isinstance(result, dict):
        raise AssertionError(
            f"Planner returned {type(result).__name__}"
        )

    return result


def fast_enabled(result, colors=True, text=True):
    return render(
        BLOCK["if"],
        h47e_home_colors_enabled=colors,
        h47e_home_text_enabled=text,
        h47e_home_appearance=result,
    )


def fast_packets(result):
    packets = []

    for branch in BLOCK["then"]:
        context = {
            "h47e_home_appearance": result,
        }

        if render(branch["if"], **context):
            for action in branch["then"]:
                if "action" in action:
                    packets.append((
                        action["action"],
                        render(action["data"], **context),
                    ))

    return packets


class TestAppearancePlanner(unittest.TestCase):

    def test_four_home_values(self):
        items = [
            make_item(i)
            for i in range(1, 5)
        ]

        actual = plan(items)

        expected_ids = []

        for i in range(1, 5):
            expected_ids.extend([
                f"value{i:02d}",
                f"value{i:02d}_icon",
            ])

        self.assertEqual(
            actual["color_ids"],
            expected_ids,
        )

        self.assertEqual(
            actual["colors"],
            [237, 243, 248, 107, 223, 197] * 4,
        )

        self.assertEqual(
            actual["text_ids"],
            [f"value{i:02d}_icon" for i in range(1, 5)],
        )

        self.assertEqual(
            actual["texts"],
            [SPECIAL_ICONS["water-percent"]] * 4,
        )

        self.assertTrue(actual["valid"])
        self.assertTrue(fast_enabled(actual))

        packets = fast_packets(actual)

        self.assertEqual(len(packets), 2)

        self.assertTrue(
            packets[0][0].endswith("_component_color_batch")
        )

        self.assertTrue(
            packets[1][0].endswith("_component_text_batch")
        )

        self.assertEqual(
            packets[0][1],
            {
                "pages": ["home"] * 8,
                "ids": expected_ids,
                "colors": actual["colors"],
            },
        )

        self.assertEqual(
            packets[1][1],
            {
                "pages": ["home"] * 4,
                "ids": actual["text_ids"],
                "lengths": [1] * 4,
                "texts": actual["texts"],
            },
        )

    def test_empty_configuration(self):
        actual = plan([])

        self.assertTrue(actual["valid"])
        self.assertTrue(fast_enabled(actual))
        self.assertEqual(fast_packets(actual), [])

    def test_default_colors_skipped(self):
        actual = plan([
            make_item(
                1,
                label_color_rgb=DEFAULT_COLOR,
                icon_color_rgb=DEFAULT_COLOR,
            )
        ])

        self.assertEqual(actual["color_ids"], [])
        self.assertEqual(actual["colors"], [])
        self.assertEqual(len(actual["text_ids"]), 1)

        packets = fast_packets(actual)

        self.assertEqual(len(packets), 1)
        self.assertTrue(
            packets[0][0].endswith("_component_text_batch")
        )

    def test_invalid_entities_skipped(self):
        for entity in [None, [], "", "invalid", "a.b.c"]:
            with self.subTest(entity=entity):
                actual = plan([
                    make_item(1, entity=entity)
                ])

                self.assertEqual(actual, plan([]))

        item = make_item(1)
        del item["entity"]

        self.assertEqual(plan([item]), plan([]))

    def test_rgb_boundaries(self):
        for rgb in [
            [0, 0, 0],
            [255, 255, 255],
            [0, 128, 255],
        ]:
            with self.subTest(rgb=rgb):
                actual = plan([
                    make_item(1, label_color_rgb=rgb)
                ])

                self.assertTrue(actual["valid"])
                self.assertTrue(fast_enabled(actual))
                self.assertEqual(actual["colors"][:3], rgb)

    def test_invalid_rgb_requires_fallback(self):
        for rgb in [
            [-1, 0, 0],
            [256, 0, 0],
            [1.5, 2, 3],
            ["1", 2, 3],
            [True, 2, 3],
        ]:
            with self.subTest(rgb=rgb):
                actual = plan([
                    make_item(1, label_color_rgb=rgb)
                ])

                self.assertFalse(actual["valid"])
                self.assertFalse(fast_enabled(actual))

    def test_unsupported_color_values_skipped(self):
        for rgb in [None, [], [1, 2], "invalid"]:
            with self.subTest(rgb=rgb):
                actual = plan([
                    make_item(1, label_color_rgb=rgb)
                ])

                self.assertTrue(actual["valid"])

                self.assertEqual(
                    actual["color_ids"],
                    ["value01_icon"],
                )

    def test_standard_icon_lookup(self):
        for index, icon in enumerate([
            "bed",
            "teddy-bear",
            "shower-head",
        ]):
            with self.subTest(icon=icon):
                actual = plan([
                    make_item(1, icon=f"mdi:{icon}")
                ])

                self.assertEqual(
                    actual["texts"],
                    [chr(57344 + index)],
                )

    def test_unknown_icons_skipped(self):
        for icon in [None, "", "invalid", "mdi:unknown"]:
            with self.subTest(icon=icon):
                actual = plan([
                    make_item(1, icon=icon)
                ])

                self.assertEqual(actual["text_ids"], [])
                self.assertEqual(actual["texts"], [])

                packets = fast_packets(actual)

                self.assertEqual(len(packets), 1)

                self.assertTrue(
                    packets[0][0].endswith(
                        "_component_color_batch"
                    )
                )


class TestAppearanceFallback(unittest.TestCase):

    def test_feature_flags(self):
        result = plan([make_item(1)])

        for colors in [False, True]:
            for text in [False, True]:
                with self.subTest(colors=colors, text=text):
                    self.assertEqual(
                        fast_enabled(result, colors, text),
                        colors and text,
                    )

    def test_other_page_requires_fallback(self):
        result = plan([
            make_item(1, page="entitypage01")
        ])

        self.assertFalse(fast_enabled(result))

    def test_packet_size_limit(self):
        result = plan([
            make_item(i)
            for i in range(1, 6)
        ])

        self.assertFalse(fast_enabled(result))

    def test_malformed_packets(self):
        original = plan([make_item(1)])

        for field in [
            "colors",
            "text_pages",
            "texts",
        ]:
            with self.subTest(field=field):
                broken = copy.deepcopy(original)
                broken[field].pop()

                self.assertFalse(fast_enabled(broken))

    def test_legacy_branch_preserved(self):
        services = [
            node["action"].split("}}_")[-1]
            for node in walk(BLOCK["else"])
            if isinstance(node.get("action"), str)
        ]

        self.assertEqual(
            services,
            [
                "component_color_batch",
                "component_color",
                "component_color",
                "component_text_list",
            ],
        )

        aliases = {
            node.get("alias")
            for node in walk(BLOCK["else"])
        }

        self.assertTrue({
            "Home page - Values 01 - 04",
            "Batch colors - Home value",
            "Text color",
            "Icon color",
            "Icon",
        }.issubset(aliases))


if __name__ == "__main__":
    unittest.main(verbosity=2)
