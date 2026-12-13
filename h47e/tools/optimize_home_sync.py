#!/usr/bin/env python3

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]

FILE = (
    ROOT /
    "hmi/src/nspanel_landscape/pages/home_simple.nx"
)

source = FILE.read_text(encoding="utf-8")

marker = "// H47E Performance 9.1.1"

assert marker not in source, "Already optimized"

start = source.index("on tm_sync.timer:")
end = source.index("on time.down:", start)

original = source[start:end]

assert "vis_shown.val=-1" in source[:start]
assert "tm_sync.tim=1000" in original

pattern = re.compile(
    r"^(\s*)([a-zA-Z0-9_]+\.(?:txt|pco|pic))"
    r"=(.+)$"
)

result = []
count = 0

for line in original.splitlines():

    match = pattern.fullmatch(line)

    if not match:
        result.append(line)
        continue

    indent, target, value = match.groups()

    if value == "home.weather.pic+136":

        result.append(
            indent + "sys0=home.weather.pic+136"
        )

        value = "sys0"

    result.extend([
        indent + f"if(vis_shown.val==-1||{target}!={value})",
        indent + "{",
        indent + f"  {target}={value}",
        indent + "}"
    ])

    count += 1

assert count == 60, (
    f"Unexpected assignment count: {count}"
)

while result and not result[-1].strip():
    result.pop()

result.extend([
    "  vis_shown.val=0",
    "",
    ""
])

updated = "\n".join(result)

updated = updated.replace(
    "on tm_sync.timer:\n",
    "on tm_sync.timer:\n  " + marker + "\n",
    1
)

output = source[:start] + updated + source[end:]

assert output[:start] == source[:start]
assert output[output.index("on time.down:"):] == source[end:]

FILE.write_text(
    output.rstrip() + "\n",
    encoding="utf-8"
)

print(f"OK: Optimized assignments: {count}")
print("OK: First refresh preserved")
print("OK: Touch handlers unchanged")
print("OK: Navigation unchanged")
print("OK: Timer interval unchanged")
print("OK: H47E Performance 9.1.1")
