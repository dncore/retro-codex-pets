#!/usr/bin/env python3
"""Build the V1 compatibility sheets used by ChatGPT web's Upload pet picker.

The pets in this repository are V2 packages: 1536x2288, 8x11, with the neutral
frame in row 0 column 6 and the 16 look-direction poses in rows 9-10.  ChatGPT
web's Settings > Personalization > Pet > Upload pet still requires the V1
layout: a transparent PNG or WebP exactly 1536x1872 (8x9, 57 frames).

A V1 compatibility sheet is derived from the V2 sheet:

* keep rows 0-8 (the nine standard animation rows);
* clear row 0 column 6 -- that slot is the V2 neutral frame, but in V1 it is an
  unused cell and must be fully transparent (a naive crop fails V1 validation
  with "idle row 0 unused column 6 is not transparent");
* drop rows 9-10 (the look directions do not exist in V1);
* keep hidden RGB zero under every transparent pixel.

The lossless WebP is written next to the V2 sheet as `spritesheet-v1.webp`
(for ChatGPT web's Upload pet picker), and a complete V1 package is written to
`pets-v1/<id>/` -- `pet.json` with `spriteVersionNumber: 1` and that same
1536x1872 sheet as `spritesheet.webp`.  That package is the fallback for
Windows desktop builds that silently ignore V2 custom pets (openai/codex#33220);
it installs under `<id>-v1` so it can coexist with the V2 package.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

COLUMNS = 8
CELL_W, CELL_H = 192, 208
V2_ROWS = 11
V1_ROWS = 9
V2_SIZE = (COLUMNS * CELL_W, V2_ROWS * CELL_H)
V1_SIZE = (COLUMNS * CELL_W, V1_ROWS * CELL_H)
V2_FRAME_COUNTS = (6, 8, 8, 4, 5, 8, 6, 6, 6, 8, 8)
V1_FRAME_COUNTS = V2_FRAME_COUNTS[:V1_ROWS]
V1_NAME = "spritesheet-v1.webp"
V1_PACKAGES_DIRNAME = "pets-v1"
V1_ID_SUFFIX = "-v1"


def clear_transparent_rgb(image: Image.Image) -> Image.Image:
    """Make every fully transparent pixel exactly (0, 0, 0, 0)."""
    px = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = px[x, y]
            if a == 0 and (r or g or b):
                px[x, y] = (0, 0, 0, 0)
    return image


def derive_v1(sheet: Image.Image) -> Image.Image:
    if sheet.size != V2_SIZE:
        raise ValueError(f"expected a {V2_SIZE[0]}x{V2_SIZE[1]} V2 sheet, got {sheet.size[0]}x{sheet.size[1]}")
    v1 = sheet.crop((0, 0, V1_SIZE[0], V1_SIZE[1])).copy()
    v1.paste((0, 0, 0, 0), (6 * CELL_W, 0, 7 * CELL_W, CELL_H))
    return clear_transparent_rgb(v1)


def validate_v1(path: Path, image: Image.Image) -> list[str]:
    errors: list[str] = []
    if image.size != V1_SIZE:
        errors.append(f"expected {V1_SIZE[0]}x{V1_SIZE[1]}, got {image.size[0]}x{image.size[1]}")
    if image.mode != "RGBA":
        errors.append(f"expected RGBA, got {image.mode}")
    if errors:
        return errors
    alpha = image.getchannel("A")
    for row, frame_count in enumerate(V1_FRAME_COUNTS):
        for col in range(COLUMNS):
            box = (col * CELL_W, row * CELL_H, (col + 1) * CELL_W, (row + 1) * CELL_H)
            visible = sum(alpha.crop(box).histogram()[1:])
            if col < frame_count and visible < 50:
                errors.append(f"row {row} col {col} is empty or too sparse ({visible} pixels)")
            if col >= frame_count and visible != 0:
                errors.append(f"row {row} unused col {col} is not transparent ({visible} pixels)")
    data = image.tobytes()
    residue = sum(1 for i in range(0, len(data), 4) if data[i + 3] == 0 and (data[i] or data[i + 1] or data[i + 2]))
    if residue:
        errors.append(f"{residue} transparent pixels carry non-zero RGB")
    return errors


def v1_manifest(pet_id: str, v2_manifest: dict) -> dict:
    """The manifest of the standalone V1 fallback package for one pet."""
    description = v2_manifest.get("description", "")
    return {
        "id": f"{pet_id}{V1_ID_SUFFIX}",
        "displayName": f"{v2_manifest.get('displayName', pet_id)} (V1)",
        "description": (description + " " if description else "")
        + "V1 compatibility build with the nine standard animations and no look-direction poses.",
        "spriteVersionNumber": 1,
        "spritesheetPath": "spritesheet.webp",
    }


def manifest_text(manifest: dict) -> str:
    return json.dumps(manifest, indent=2) + "\n"


def pet_ids(pets_dir: Path, wanted: list[str] | None) -> list[str]:
    available = sorted(p.name for p in pets_dir.iterdir() if (p / "pet.json").is_file())
    if not wanted:
        return available
    unknown = sorted(set(wanted) - set(available))
    if unknown:
        raise SystemExit(f"unknown pet id(s): {', '.join(unknown)}; available: {', '.join(available)}")
    return wanted


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pets-dir", type=Path, default=Path(__file__).resolve().parent.parent / "pets")
    parser.add_argument("--pets", nargs="*", help="only process these pet ids")
    parser.add_argument("--check", action="store_true", help="verify the committed V1 sheets and packages instead of writing them")
    args = parser.parse_args()

    root = args.pets_dir.resolve().parent
    pets_dir = args.pets_dir.resolve()
    v1_packages_dir = root / V1_PACKAGES_DIRNAME
    failed = False
    for pet_id in pet_ids(pets_dir, args.pets):
        pkg = pets_dir / pet_id
        manifest = json.loads((pkg / "pet.json").read_text(encoding="utf-8"))
        v2_path = pkg / manifest.get("spritesheetPath", "spritesheet.webp")
        with Image.open(v2_path) as opened:
            v2 = clear_transparent_rgb(opened.convert("RGBA"))
        expected = derive_v1(v2)
        out = pkg / V1_NAME
        pkg_out = v1_packages_dir / pet_id
        pkg_manifest_path = pkg_out / "pet.json"
        pkg_sheet_path = pkg_out / "spritesheet.webp"
        expected_manifest = v1_manifest(pet_id, manifest)

        if args.check:
            problems: list[str] = []
            if not out.is_file():
                print(f"{pet_id}: MISSING {V1_NAME}", file=sys.stderr)
                failed = True
                continue
            with Image.open(out) as opened:
                actual = opened.convert("RGBA")
            problems.extend(validate_v1(out, actual))
            if actual.tobytes() != expected.tobytes():
                problems.append(f"{V1_NAME} does not match rows 0-8 of {v2_path.name} with row 0 column 6 cleared")

            if not pkg_manifest_path.is_file():
                problems.append(f"missing {V1_PACKAGES_DIRNAME}/{pet_id}/pet.json")
            else:
                actual_manifest = json.loads(pkg_manifest_path.read_text(encoding="utf-8"))
                if actual_manifest != expected_manifest:
                    problems.append(f"{V1_PACKAGES_DIRNAME}/{pet_id}/pet.json does not match the expected V1 manifest")
            if not pkg_sheet_path.is_file():
                problems.append(f"missing {V1_PACKAGES_DIRNAME}/{pet_id}/spritesheet.webp")
            else:
                if pkg_sheet_path.read_bytes() != out.read_bytes():
                    problems.append(f"{V1_PACKAGES_DIRNAME}/{pet_id}/spritesheet.webp differs from {V1_NAME}")
                with Image.open(pkg_sheet_path) as opened:
                    pkg_actual = opened.convert("RGBA")
                if pkg_actual.tobytes() != expected.tobytes():
                    problems.append(f"{V1_PACKAGES_DIRNAME}/{pet_id}/spritesheet.webp does not match the V1 export")

            if problems:
                print(f"{pet_id}: FAIL: {'; '.join(problems)}", file=sys.stderr)
                failed = True
            else:
                print(f"{pet_id}: ok ({V1_NAME}, {V1_PACKAGES_DIRNAME}/{pet_id}/pet.json, {out.stat().st_size} bytes)")
        else:
            expected.save(out, "WEBP", lossless=True, method=6)
            problems = validate_v1(out, expected)
            pkg_out.mkdir(parents=True, exist_ok=True)
            pkg_manifest_path.write_text(manifest_text(expected_manifest), encoding="utf-8")
            pkg_sheet_path.write_bytes(out.read_bytes())
            if problems:
                print(f"{pet_id}: FAIL: {'; '.join(problems)}", file=sys.stderr)
                failed = True
            else:
                print(
                    f"{pet_id}: wrote {out.relative_to(root)} and "
                    f"{pkg_out.relative_to(root)}/pet.json ({out.stat().st_size} bytes)"
                )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
