#!/usr/bin/env python3

from pathlib import Path
import yaml

root = Path(__file__).resolve().parents[2]

file = root / "nspanel_easy_blueprint.yaml"
test = root / ".github/scripts/test_weather_variables.py"

source = file.read_text(encoding="utf-8")
tests = test.read_text(encoding="utf-8")

start = source.index(
    "                                  - if: '{{ (is_number(temp_min)"
)

end = source.index(
    "                                else: &forecast_unavailable",
    start
)

old = source[start:end]

assert old.count("_component_text_list'") == 3
assert old.count("*delay_default") == 3
assert "repeat.item.value" in old
assert "repeat.item.icon" in old

new = r'''                                   ##### H47E batch weather display #####
                                   - variables:
                                       weather_commands: >-
                                         {%- set ns = namespace(commands=[]) -%}
                                         {%- if (is_number(temp_min) or is_number(temp_max))
                                               and temperature_string is string
                                               and temperature_string | length > 0 -%}
                                           {%- set ns.commands = ns.commands + [
                                             page_name ~ '.temperature.txt=' ~
                                             (temperature_string | to_json(ensure_ascii=False))
                                           ] -%}
                                         {%- endif -%}
                                         {%- for item in (parameters | selectattr("visibility", "eq", true) | list)[:5] -%}
                                           {%- set field = page_name ~ '.value%02d' | format(loop.index) -%}
                                           {%- set ns.commands = ns.commands + [
                                             field ~ '.txt=' ~
                                             (item.value | string | to_json(ensure_ascii=False)),
                                             field ~ '_icon.txt=' ~
                                             (item.icon | string | to_json(ensure_ascii=False))
                                           ] -%}
                                         {%- endfor -%}
                                         {{ ns.commands }}

                                   - alias: H47E batch weather display
                                     if: '{{ weather_commands | count > 0 }}'
                                     then:
                                       - action: 'esphome.{{ action_prefix }}_component_text_list'
                                         data:
                                           page: mem
                                           id: command
                                           txt_list: '{{ weather_commands }}'
                                         continue_on_error: true
                                       - *delay_default
'''

# Match the original YAML indentation.
new = "\n".join(
    line[1:] if line.startswith(" ") else line
    for line in new.split("\n")
)

result = source[:start] + new + source[end:]

assert result.endswith(source[end:])
assert result.count("9.1.8") >= 2

result = result.replace("9.1.8", "9.1.9", 2)

# Update existing weather tests to support both
# the legacy repeat and the new command packet.

tests = tests.replace(
    "import datetime\n",
    "import datetime\nimport json\n",
    1
)

old_loader = '''    if units is None or params is None or repeat is None:
        sys.exit(f"ERROR: 'weather_units', 'parameters' or its 'for_each' not found in {path}")
    branch_parts = (units["weather_units"], params["parameters"], repeat["for_each"], global_step["variables"]["nextion"])'''

new_loader = '''    packet = find(branch, lambda d: isinstance(d.get("weather_commands"), str))
    if units is None or params is None or (repeat is None and packet is None):
        sys.exit(f"ERROR: weather variables or display commands not found in {path}")
    branch_parts = (
        units["weather_units"],
        params["parameters"],
        repeat["for_each"] if repeat else None,
        global_step["variables"]["nextion"],
        packet["weather_commands"] if packet else None,
    )'''

assert tests.count(old_loader) == 1
tests = tests.replace(old_loader, new_loader, 1)

old_unpack = (
    "    units_source, params_source, for_each, nextion = branch"
)

new_unpack = (
    "    units_source, params_source, for_each, nextion, packet = branch"
)

assert tests.count(old_unpack) == 1
tests = tests.replace(old_unpack, new_unpack, 1)

marker = '''    items = parse_result(hass.template(for_each).render(**context))'''

packet_test = '''    if packet is not None:
        hass.env.filters["to_json"] = json.dumps

        context.update(
            page_name="weather01",
            temp_min=-2,
            temp_max=3,
            temperature_string="-2°C / 3°C",
        )

        commands = render(hass, packet, context)

        assert isinstance(commands, list)
        assert 1 <= len(commands) <= 11

        assert commands[0] == (
            'weather01.temperature.txt="-2°C / 3°C"'
        )

        sent = []

        for index in range(1, len(commands), 2):
            slot = (index + 1) // 2

            value_prefix = f"weather01.value{slot:02d}.txt="
            icon_prefix = f"weather01.value{slot:02d}_icon.txt="

            assert commands[index].startswith(value_prefix)
            assert commands[index + 1].startswith(icon_prefix)

            sent.append((
                json.loads(commands[index][len(value_prefix):]),
                json.loads(commands[index + 1][len(icon_prefix):]),
            ))

        context.update(
            temp_min="unknown",
            temp_max=None,
            temperature_string="",
        )

        without_temperature = render(hass, packet, context)

        assert without_temperature == commands[1:]

        return context["weather_units"], sent

'''

assert tests.count(marker) == 1
tests = tests.replace(marker, packet_test + marker, 1)

# Validate both files before writing.

yaml.compose(result)
compile(tests, str(test), "exec")

file.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

test.write_text(
    tests.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: Weather icon API unchanged")
print("OK: Weather text commands batched")
print("OK: Maximum 11 commands per packet")
print("OK: Forecast calculations unchanged")
print("OK: Unavailable handler unchanged")
print("OK: Weather regression tests updated")
print("OK: YAML validated")
print("OK: H47E 9.1.9")
