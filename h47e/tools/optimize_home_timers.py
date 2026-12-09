#!/usr/bin/env python3

from pathlib import Path
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]
PAGES = ROOT / "hmi/src/nspanel_landscape/pages"

nx = PAGES / "home_simple.nx"
toml = PAGES / "home_simple.page.toml"

source = nx.read_text(encoding="utf-8")
page = toml.read_text(encoding="utf-8")

assert "H47E Performance 9.1.1" in source
assert source.count("tm_sync.tim=1000") == 1

source = source.replace(
    "tm_sync.tim=1000",
    "tm_sync.tim=500",
    1
)

source = source.replace(
    "// H47E Performance 9.1.1",
    "// H47E Performance 9.1.2",
    1
)

changes = {
    "tm_sync": (1000, 500),
    "short_click_tm": (100, 50)
}

for name, (old, new) in changes.items():

    pattern = (
        rf'(name = "{name}"\n'
        rf'type = "timer"\n'
        rf'tim = ){old}(?=\n)'
    )

    page, count = re.subn(
        pattern,
        lambda m: m.group(1) + str(new),
        page
    )

    assert count == 1, name

    print(f"OK: {name}: {old} -> {new} ms")

parsed = tomllib.loads(page)

timers = {
    c["name"]: c["tim"]
    for c in parsed["component"]
    if c["type"] == "timer"
}

assert timers["tm_sync"] == 500
assert timers["short_click_tm"] == 50
assert timers["click_timer"] == 800
assert timers["tm_home"] == 800

nx.write_text(
    source.rstrip() + "\n",
    encoding="utf-8"
)

toml.write_text(
    page.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: TOML validated")
print("OK: Long press unchanged")
print("OK: H47E Performance 9.1.2")
