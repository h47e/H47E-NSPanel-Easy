"""Regression tests for batched and legacy home controls."""

import itertools
import unittest

from test_blueprint import BLUEPRINT, ENV, walk, render


ENV.filters["bool"] = bool

IDS = [
    "climate_chip_visibility",
    "chip_font",
    "chip_calendar_lead",
    "custom_buttons_font",
    "unavailable_behavior",
    "custom_buttons_confirm",
]


def find_block():
    matches = [
        node for node in walk(BLUEPRINT["actions"])
        if node.get("alias") == "Batch values - Home controls"
    ]

    if len(matches) != 1:
        raise AssertionError(
            f"Expected one Home controls block, got {len(matches)}"
        )

    return matches[0]


BLOCK = find_block()


def evaluate(value, context, inputs):
    if isinstance(value, str):

        if value.startswith("!input "):
            return inputs[value[7:]]

        if "{{" in value or "{%" in value:
            return render(value, **context)

        return value

    if isinstance(value, list):
        return [
            evaluate(item, context, inputs)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: evaluate(item, context, inputs)
            for key, item in value.items()
        }

    return value


def execute_controls(enabled, inputs):
    context = {"h47e_values_enabled": enabled}
    calls = []

    def execute(actions):
        for action in actions:

            if "variables" in action:
                values = evaluate(
                    action["variables"],
                    context,
                    inputs,
                )
                context.update(values)

            elif "sequence" in action:
                execute(action["sequence"])

            elif "action" in action:
                service = action["action"]

                if service.endswith("_component_val_batch"):
                    calls.append((
                        service,
                        evaluate(
                            action["data"],
                            context,
                            inputs,
                        ),
                    ))

                elif service.endswith("_component_val"):
                    calls.append((
                        service,
                        evaluate(
                            action["data"],
                            context,
                            inputs,
                        ),
                    ))

                else:
                    raise AssertionError(
                        f"Unexpected service: {service}"
                    )

            elif "delay" in action:
                continue

            else:
                raise AssertionError(
                    f"Unexpected action: {action}"
                )

    condition = evaluate(
        BLOCK["if"],
        context,
        inputs,
    )

    execute(
        BLOCK["then"]
        if condition
        else BLOCK["else"]
    )

    return calls


class TestHomeControls(unittest.TestCase):

    def check_controls(
        self,
        visibility,
        calendar,
        confirmations,
        chip_font=8,
        custom_font=8,
        unavailable=1,
    ):
        inputs = {
            "climate_chip_visibility": visibility,
            "chip_calendar_lead": calendar,
            "chip_font_size": chip_font,
            "custom_buttons_font_size": custom_font,
            "unavailable_behavior": unavailable,
        }

        for index, value in enumerate(
            confirmations, start=1
        ):
            inputs[
                f"home_custom_button{index:02d}_confirm"
            ] = value

        duration = (
            calendar
            if isinstance(calendar, dict)
            else {}
        )

        def number(value):
            try:
                return int(value or 0)
            except (TypeError, ValueError):
                return 0

        minutes = (
            number(duration.get("days")) * 1440
            + number(duration.get("hours")) * 60
            + number(duration.get("minutes"))
        )

        mask = sum(
            1 << index
            for index, enabled in enumerate(confirmations)
            if enabled
        )

        expected = [
            {"always": 1, "never": 2}.get(visibility, 0),
            chip_font,
            minutes,
            custom_font,
            unavailable,
            mask,
        ]

        fast = execute_controls(True, inputs)

        self.assertEqual(len(fast), 1)

        service, packet = fast[0]

        self.assertTrue(
            service.endswith("_component_val_batch")
        )

        self.assertEqual(packet["pages"], ["mem"] * 6)
        self.assertEqual(packet["ids"], IDS)
        self.assertEqual(packet["values"], expected)

        for value in packet["values"]:
            self.assertIs(type(value), int)

        legacy = execute_controls(False, inputs)

        self.assertEqual(len(legacy), 6)

        restored = []

        for service, data in legacy:
            self.assertTrue(
                service.endswith("_component_val")
            )

            self.assertEqual(data["page"], "mem")

            restored.append((
                data["id"],
                int(str(data["val"]).strip()),
            ))

        self.assertEqual(
            restored,
            list(zip(IDS, expected)),
        )

    def test_all_confirmation_masks(self):
        for flags in itertools.product(
            [False, True], repeat=7
        ):
            with self.subTest(flags=flags):
                self.check_controls(
                    "always",
                    {},
                    flags,
                )

    def test_calendar_and_visibility(self):
        durations = [
            {},
            None,
            "invalid",
            {"days": 1},
            {"hours": 9},
            {"minutes": 30},
            {"days": 2, "hours": 3, "minutes": 15},
            {"days": None, "hours": "", "minutes": 0},
            {"hours": "invalid", "minutes": "15"},
        ]

        for visibility in [
            "always",
            "never",
            "active",
        ]:
            for duration in durations:
                with self.subTest(
                    visibility=visibility,
                    duration=duration,
                ):
                    self.check_controls(
                        visibility,
                        duration,
                        [False] * 7,
                    )

    def test_fonts_and_unavailable_behavior(self):
        for chip_font in [6, 8, 10, 12]:
            for custom_font in [6, 8, 10, 12]:
                for unavailable in [0, 1, 2]:
                    with self.subTest(
                        chip_font=chip_font,
                        custom_font=custom_font,
                        unavailable=unavailable,
                    ):
                        self.check_controls(
                            "always",
                            {"hours": 1},
                            [True] * 7,
                            chip_font,
                            custom_font,
                            unavailable,
                        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
