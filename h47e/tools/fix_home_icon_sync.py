#!/usr/bin/env python3

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FILE = (
    ROOT /
    "hmi/src/nspanel_landscape/pages/home_simple.nx"
)

source = FILE.read_text(encoding="utf-8")

old = """  if(appearance_ok.val==0)
  {
    icon01.txt=home.button01.txt
    icon02.txt=home.button02.txt
    icon03.txt=home.button03.txt
    icon04.txt=home.button04.txt
    icon05.txt=home.button05.txt
    icon06.txt=home.button07.txt
  }"""

assert source.count(old) == 1, (
    "Original icon block not found"
)

lines = [
    "  // H47E 9.1.3: never overwrite configured icons"
]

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

    print(f"OK: {target} fallback protected")

new = "\n".join(lines)

result = source.replace(old, new, 1)

assert result.replace(new, old, 1) == source

FILE.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: All six icons protected")
print("OK: Navigation unchanged")
print("OK: Colors unchanged")
print("OK: Timers unchanged")
print("OK: H47E 9.1.3")
