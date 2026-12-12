#!/usr/bin/env python3

from pathlib import Path
import re
import yaml
import tomllib

root = Path(__file__).resolve().parents[2]

pages = root / "hmi/src/nspanel_landscape/pages"

nx = pages / "home_simple.nx"
toml = pages / "home_simple.page.toml"
bp = root / "nspanel_easy_blueprint.yaml"

source = nx.read_text(encoding="utf-8")
page = toml.read_text(encoding="utf-8")
blueprint = bp.read_text(encoding="utf-8")

assert "// H47E 9.1.5" in source
assert 'name = "glyph01"' not in page

# Create six global text variables.
# Append only: existing component IDs stay unchanged.

for i in range(1, 7):

    slot = f"{i:02d}"

    page = page.rstrip() + f'''

[[component]]
name = "glyph{slot}"
type = "variable"
vscope = 1
sta = 1
txt = ""
txt_maxl = 5
'''

# Replace icon synchronization section.

start = source.index("  // H47E 9.1.5")
end = source.index("on time.down:", start)

old = source[start:end]

lines = [
    "  // H47E 9.1.6: buffered icon synchronization",
    "  sys0=1",
    "  if(appearance_ok.val!=1)",
    "  {",
    "    sys0=0",
    "  }"
]

for i in range(1, 7):

    slot = f"{i:02d}"

    lines.extend([
        f'  if(glyph{slot}.txt=="")',
        "  {",
        "    sys0=0",
        "  }"
    ])

lines.extend([
    "  if(sys0==1)",
    "  {"
])

# Apply icons and colors only when all glyphs arrived.

for i in range(1, 7):

    slot = f"{i:02d}"

    lines.extend([
        f"    if(nav{slot}.val>0)",
        "    {",
        f"      if(icon{slot}.txt!=glyph{slot}.txt)",
        "      {",
        f"        icon{slot}.txt=glyph{slot}.txt",
        "      }",
        f"      if(auto{slot}.val==1&&nav{slot}.val==10)",
        "      {",
        f"        icon{slot}.pco=home.button07.pco",
        f"      }}else if(auto{slot}.val==1&&nav{slot}.val==11)",
        "      {",
        f"        icon{slot}.pco=home.button{slot}.pco",
        "      }else",
        "      {",
        f"        icon{slot}.pco=col{slot}.val",
        "      }",
        "    }"
    ])

lines.extend([
    "    sys0=nav_visible.val",
    "    if(vis_shown.val!=sys0)",
    "    {",
    "      vis_shown.val=sys0"
])

for i in range(1, 7):

    slot = f"{i:02d}"

    lines.extend([
        f"      if(nav{slot}.val>0)",
        "      {",
        f"        vis icon{slot},1",
        "      }else",
        "      {",
        f"        vis icon{slot},0",
        "      }"
    ])

lines.extend([
    "    }",
    "  }",
    "",
    ""
])

updated = source[:start] + "\n".join(lines) + source[end:]

assert updated[updated.index("on time.down:"):] == source[end:]

# Redirect Blueprint glyph writes into invisible variables.

begin = blueprint.index(
    "                          - alias: H47E tile 01 appearance"
)

finish = blueprint.index(
    "                          - alias: Temperatures appearance",
    begin
)

block = blueprint[begin:finish]

block, count = re.subn(
    r"(?m)^(\s+id: )icon(0[1-6])$",
    r"\g<1>glyph\2",
    block
)

assert count == 6, count

# Clear the staging buffer before each setup.

reset = [
    "                          - alias: H47E reset icon buffer",
    "                            action: 'esphome.{{ action_prefix }}_component_text_list'",
    "                            data:",
    "                              page: mem",
    "                              id: command",
    "                              txt_list:",
    "                                - 'home_simple.appearance_ok.val=0'"
]

for i in range(1, 7):
    reset.append(
        f"""                                - 'home_simple.glyph{i:02d}.txt=""'"""
    )

reset.extend([
    "                            continue_on_error: true",
    "                          - *delay_boot",
    ""
])

blueprint = (
    blueprint[:begin] +
    "\n".join(reset) +
    block +
    blueprint[finish:]
)

assert blueprint.count("9.0.7") >= 2

blueprint = blueprint.replace("9.0.7", "9.1.6", 2)

blueprint = blueprint.replace(
    "/refs/heads/h47e/minimal-1.5/nspanel_easy_blueprint.yaml",
    "/refs/heads/h47e/performance-1.6/nspanel_easy_blueprint.yaml",
    1
)

# Validate before saving.

parsed = tomllib.loads(page)
names = [c["name"] for c in parsed["component"]]

assert len(names) == len(set(names))

for i in range(1, 7):
    assert f"glyph{i:02d}" in names

yaml.compose(blueprint)

nx.write_text(
    updated.rstrip() + "\n",
    encoding="utf-8"
)

toml.write_text(
    page.rstrip() + "\n",
    encoding="utf-8"
)

bp.write_text(
    blueprint.rstrip() + "\n",
    encoding="utf-8"
)

print("OK: Six invisible glyph buffers")
print("OK: Wait for all six glyphs")
print("OK: Automatic alarm color preserved")
print("OK: Navigation unchanged")
print("OK: YAML and TOML validated")
print("OK: H47E 9.1.6")
