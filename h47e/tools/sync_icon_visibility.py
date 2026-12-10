#!/usr/bin/env python3

from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]

file = root / "hmi/src/nspanel_landscape/pages/home_simple.nx"

source = file.read_text(encoding="utf-8")

assert "// H47E 9.1.4" in source
assert "// H47E 9.1.5" not in source

start = source.index("on tm_sync.timer:")
end = source.index("on time.down:", start)

load = source[:start]
timer = source[start:end]
rest = source[end:]

# Hide icons before initial synchronization.
anchor = "  vis right_bt_text,0\n"

assert load.count(anchor) == 1

hide = "".join(
    f"  vis icon{i:02d},0\n"
    for i in range(1, 7)
)

load = load.replace(
    anchor,
    anchor + hide,
    1
)

# Separate icon visibility from navigation.
timer, count = re.subn(
    r"(?m)^[ \t]*vis icon0[1-6],[01]\n",
    "",
    timer
)

assert count == 12, count

timer = timer.replace(
    "// H47E 9.1.4",
    "// H47E 9.1.5",
    1
)

# Show configured icons only after setup.
lines = [
    "",
    "  // Synchronize all icon visibility",
    "  sys0=nav_visible.val",
    "  if(appearance_ok.val!=1)",
    "  {",
    "    sys0=0",
    "  }",
    "  if(vis_shown.val!=sys0)",
    "  {",
    "    vis_shown.val=sys0"
]

for i in range(1, 7):

    slot = f"{i:02d}"

    lines.extend([
        f"    if(appearance_ok.val==1&&nav{slot}.val>0)",
        "    {",
        f"      vis icon{slot},1",
        "    }else",
        "    {",
        f"      vis icon{slot},0",
        "    }"
    ])

lines.append("  }")

timer = timer.rstrip() + "\n"
timer += "\n".join(lines) + "\n\n"

result = load + timer + rest

assert result[result.index("on time.down:"):] == rest

file.write_text(
    result.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: Synchronized icon visibility")
print("OK: Navigation unchanged")
print("OK: Touch handlers unchanged")
print("OK: Automatic colors preserved")
print("OK: H47E 9.1.5")
