#!/usr/bin/env python3
"""Validate every package: V2 desktop pets, V1 web sheets, and the standalone V1 fallback packages."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

from make_v1_sheets import (
    V1_FRAME_COUNTS,
    V1_ID_SUFFIX,
    V1_NAME,
    V1_PACKAGES_DIRNAME,
    V1_SIZE,
    V2_FRAME_COUNTS,
    V2_SIZE,
    derive_v1,
    v1_manifest,
)


def visible_pixels(cell: Image.Image) -> int:
    return sum(cell.getchannel("A").histogram()[1:])


def transparent_rgb_residue(image: Image.Image) -> int:
    data = image.tobytes()
    return sum(
        1
        for i in range(0, len(data), 4)
        if data[i + 3] == 0 and (data[i] or data[i + 1] or data[i + 2])
    )


def check_sheet(image: Image.Image, size: tuple[int, int], counts: tuple[int, ...], *, neutral_v2: bool) -> list[str]:
    errors: list[str] = []
    if image.size != size:
        errors.append(f"size {image.size[0]}x{image.size[1]} != {size[0]}x{size[1]}")
        return errors
    if image.mode != "RGBA":
        errors.append(f"mode {image.mode} != RGBA")
        return errors
    rows = len(counts)
    for row, frame_count in enumerate(counts):
        for col in range(8):
            box = (col * 192, row * 208, (col + 1) * 192, (row + 1) * 208)
            visible = visible_pixels(image.crop(box))
            used = col < frame_count or (neutral_v2 and row == 0 and col == 6)
            if used and visible < 50:
                errors.append(f"row {row} col {col} empty or too sparse ({visible} px)")
            if not used and visible:
                errors.append(f"row {row} unused col {col} is not transparent ({visible} px)")
    residue = transparent_rgb_residue(image)
    if residue:
        errors.append(f"{residue} transparent pixels carry non-zero RGB")
    return errors


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    pets_dir = root / "pets"
    v1_dir = root / V1_PACKAGES_DIRNAME
    bad = 0
    v2_sheets: dict[str, Image.Image] = {}
    v2_manifests: dict[str, dict] = {}

    for pkg in sorted(pets_dir.iterdir()):
        if not pkg.is_dir():
            continue
        errors: list[str] = []
        manifest_path = pkg / "pet.json"
        if not manifest_path.is_file():
            errors.append("missing pet.json")
            manifest = {}
        else:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("id") != pkg.name:
                errors.append(f"id {manifest.get('id')!r} != folder {pkg.name!r}")
            if type(manifest.get("spriteVersionNumber")) is not int or manifest.get("spriteVersionNumber") != 2:
                errors.append("spriteVersionNumber must be numeric 2")

        sheet_name = manifest.get("spritesheetPath", "spritesheet.webp")
        v2_path = pkg / sheet_name
        v2 = None
        if not v2_path.is_file():
            errors.append(f"missing {sheet_name}")
        else:
            with Image.open(v2_path) as opened:
                fmt = opened.format
                v2 = opened.convert("RGBA")
            if fmt not in {"WEBP", "PNG"}:
                errors.append(f"V2 format {fmt} is not PNG/WebP")
            errors.extend(f"V2: {e}" for e in check_sheet(v2, V2_SIZE, V2_FRAME_COUNTS, neutral_v2=True))
            v2_sheets[pkg.name] = v2
            v2_manifests[pkg.name] = manifest

        v1_path = pkg / V1_NAME
        if not v1_path.is_file():
            errors.append(f"missing {V1_NAME}")
        else:
            with Image.open(v1_path) as opened:
                fmt = opened.format
                v1 = opened.convert("RGBA")
            if fmt not in {"WEBP", "PNG"}:
                errors.append(f"V1 format {fmt} is not PNG/WebP")
            errors.extend(f"V1: {e}" for e in check_sheet(v1, V1_SIZE, V1_FRAME_COUNTS, neutral_v2=False))
            if v2 is not None:
                try:
                    expected = derive_v1(v2)
                except ValueError as exc:
                    errors.append(f"V1 derivation: {exc}")
                else:
                    if v1.tobytes() != expected.tobytes():
                        errors.append(f"V1: {V1_NAME} does not match rows 0-8 of V2 with row 0 col 6 cleared")

        status = "ok" if not errors else "BAD"
        print(f"{pkg.name:<20} V2={v2.size if v2 else '-'} {status}")
        for error in errors:
            print(f"  - {error}")
        bad += bool(errors)

    if not v1_dir.is_dir():
        print(f"missing {V1_PACKAGES_DIRNAME}/", file=sys.stderr)
        return 1
    seen_v1: set[str] = set()
    for pkg in sorted(v1_dir.iterdir()):
        if not pkg.is_dir():
            continue
        base = pkg.name
        if base not in v2_manifests:
            print(f"{V1_PACKAGES_DIRNAME}/{base}: no matching V2 package", file=sys.stderr)
            bad += 1
            continue
        seen_v1.add(base)
        errors = []
        manifest_path = pkg / "pet.json"
        if not manifest_path.is_file():
            errors.append("missing pet.json")
            manifest = {}
        else:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            expected_manifest = v1_manifest(base, v2_manifests[base])
            if manifest != expected_manifest:
                errors.append(f"manifest differs from expected V1 manifest {expected_manifest!r}")
            if manifest.get("id") != f"{base}{V1_ID_SUFFIX}":
                errors.append(f"id must be {base}{V1_ID_SUFFIX!r} so it can coexist with the V2 package")
            if type(manifest.get("spriteVersionNumber")) is not int or manifest.get("spriteVersionNumber") != 1:
                errors.append("spriteVersionNumber must be numeric 1")

        files = sorted(p.name for p in pkg.iterdir())
        if files != ["pet.json", "spritesheet.webp"]:
            errors.append(f"expected exactly pet.json and spritesheet.webp, found {files}")
        sheet_path = pkg / manifest.get("spritesheetPath", "spritesheet.webp")
        sheet = None
        if not sheet_path.is_file():
            errors.append("missing spritesheet.webp")
        else:
            with Image.open(sheet_path) as opened:
                fmt = opened.format
                sheet = opened.convert("RGBA")
            if fmt not in {"WEBP", "PNG"}:
                errors.append(f"V1 format {fmt} is not PNG/WebP")
            errors.extend(f"V1: {e}" for e in check_sheet(sheet, V1_SIZE, V1_FRAME_COUNTS, neutral_v2=False))
            if base in v2_sheets and sheet.tobytes() != derive_v1(v2_sheets[base]).tobytes():
                errors.append("spritesheet.webp does not match the V1 export of the V2 sheet")

        status = "ok" if not errors else "BAD"
        print(f"{pkg.name + '-v1':<20} V1={sheet.size if sheet else '-'} {status}")
        for error in errors:
            print(f"  - {error}")
        bad += bool(errors)

    missing = sorted(set(v2_manifests) - seen_v1)
    for base in missing:
        print(f"{base}: missing {V1_PACKAGES_DIRNAME}/{base}/", file=sys.stderr)
        bad += 1

    if bad:
        print(f"{bad} package(s) failed validation", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
