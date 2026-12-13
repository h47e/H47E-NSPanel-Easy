#!/usr/bin/env python3

from pathlib import Path
import tempfile
import subprocess
import hashlib
import shutil
import tomllib

ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "hmi/src/nspanel_landscape"
FONT_DIR = ROOT / "hmi/dev/fonts"
MANIFEST = SOURCE / "fonts.sha256"

NXWRIGHT = (
    ROOT / "hmi/dev/.cache/nxwright-a392a62/bin/nxwright"
)

INTER = Path("/usr/share/fonts/opentype/inter")

FONTS = [
    (0, 16, "Medium"),
    (1, 18, "Medium"),
    (2, 22, "Regular"),
    (3, 26, "Medium"),
    (4, 36, "Regular"),
    (5, 48, "Medium"),
    (6, 72, "Medium"),
    (11, 112, "Light"),
    (12, 188, "Light"),
]

CHARACTERS = (
    "20-7e,"
    "a0-ff,"
    "100-24f,"
    "370-3ff,"
    "400-52f,"
    "2000-206f,"
    "20a0-20cf,"
    "2100-214f,"
    "2190-21ff,"
    "2200-22ff,"
    "25a0-25ff"
)

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

assert NXWRIGHT.is_file(), "nxwright not found"

original_manifest = MANIFEST.read_text()
manifest_lines = original_manifest.splitlines()

font_index = {
    sha256(p): p
    for p in FONT_DIR.rglob("*.zi")
}

generated = []

with tempfile.TemporaryDirectory(prefix="h47e-inter-") as tmp:

    stage = Path(tmp) / "project"

    shutil.copytree(SOURCE, stage)

    (stage / "fonts").mkdir(exist_ok=True)

    # Restore original resources for nxwright.
    for line in manifest_lines:

        checksum, relative = line.split(maxsplit=1)
        relative = relative.strip()

        original = font_index[checksum]
        destination = stage / relative

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(original, destination)

    (stage / "fonts.sha256").unlink()

    for slot, height, style in FONTS:

        typeface = INTER / f"Inter-{style}.otf"

        assert typeface.is_file(), typeface

        name = f"H47EInter{style}{height}"

        print(f"\n===== {name} =====", flush=True)

        subprocess.run([
            str(NXWRIGHT),
            "font",
            str(stage),
            str(typeface),
            str(height),
            "--name", name,
            "--characters",
            "20-7e,a0-bf,400-45f"
            if slot in (11, 12)
            else CHARACTERS
        ], check=True)

        zi = stage / "fonts" / f"{name}.zi"

        assert zi.is_file(), f"Not found: {zi}"

        assert zi.stat().st_size > 1000

        generated.append((
            slot,
            height,
            style,
            zi.read_bytes()
        ))

    print("\n===== Generated fonts =====")

    for slot, height, style, data in generated:

        target = (
            FONT_DIR /
            f"H47E-Inter-{style}-{height}.zi"
        )

        target.write_bytes(data)

        checksum = sha256(target)
        relative = f"fonts/font-{slot:02d}.zi"

        matches = [
            i for i, line in enumerate(manifest_lines)
            if line.split(maxsplit=1)[1].strip()
            == relative
        ]

        assert len(matches) == 1, relative

        manifest_lines[matches[0]] = (
            f"{checksum}  {relative}"
        )

        print(
            f"ID {slot}: {target.name} "
            f"({len(data):,} bytes)"
        )

MANIFEST.write_text(
    "\n".join(manifest_lines) + "\n"
)

print("\nOK: Inter fonts installed")
print("OK: Original font IDs preserved")
