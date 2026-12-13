#!/usr/bin/env python3

from pathlib import Path

root = Path(__file__).resolve().parents[2]

file = root / "hmi/src/nspanel_landscape/pages/home_simple.nx"

source = file.read_text(encoding="utf-8")

marker = "  // H47E 9.1.3: never overwrite configured icons"

lines = [marker]

for slot in range(1, 7):

    target = f"icon{slot:02d}"
    button = 7 if slot == 6 else slot
    fallback = f"home.button{button:02d}"

    lines.extend([
        f'  if({target}.txt==""&&{fallback}.txt!="")',
        "  {",
        f"    {target}.txt={fallback}.txt",
        "  }"
    ])

old = "\n".join(lines)

assert source.count(old) == 1, "Fallback block not found"

new = """  // H47E 9.1.4
  // Tile icons are managed exclusively by Blueprint."""

result = source.replace(old, new, 1)

assert result.replace(new, old, 1) == source

file.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: All six fallback icons removed")
print("OK: Automatic alarm color preserved")
print("OK: Navigation unchanged")
print("OK: Timers unchanged")
print("OK: H47E 9.1.4")
