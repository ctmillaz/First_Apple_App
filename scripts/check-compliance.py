#!/usr/bin/env python3
"""App Store pre-flight compliance checks (stdlib only).

Validates the template's icon dimensions/color format, Info.plist export
compliance flag, PrivacyInfo.xcprivacy schema, and (optionally) the bundled
artifacts inside a built .xcarchive.
"""

from __future__ import annotations

import argparse
import plistlib
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
REQUIRED_ICON_SIZE = (1024, 1024)


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def check_png_icon(path: Path, errors: list[str]) -> None:
    if not path.is_file():
        fail(f"Missing app icon: {path}", errors)
        return

    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        fail(f"App icon is not a valid PNG file: {path}", errors)
        return

    offset = len(PNG_SIGNATURE)
    ihdr_seen = False
    has_trns = False

    while offset + 8 <= len(data):
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        chunk_type = data[offset + 4 : offset + 8]
        chunk_data_start = offset + 8
        chunk_data_end = chunk_data_start + length
        next_offset = chunk_data_end + 4  # skip CRC

        if chunk_data_end > len(data):
            fail(f"Corrupted PNG chunk in app icon: {path}", errors)
            return

        if chunk_type == b"IHDR":
            if length != 13:
                fail(f"Invalid IHDR chunk length ({length}) in {path}", errors)
                return
            width, height, bit_depth, color_type = struct.unpack(
                ">IIBB", data[chunk_data_start : chunk_data_start + 10]
            )
            ihdr_seen = True
            if (width, height) != REQUIRED_ICON_SIZE:
                fail(
                    f"App icon must be {REQUIRED_ICON_SIZE[0]}x{REQUIRED_ICON_SIZE[1]}, "
                    f"got {width}x{height}: {path}",
                    errors,
                )
            if color_type != 2:
                fail(
                    f"App icon must be opaque RGB PNG (color_type=2, no alpha), "
                    f"got color_type={color_type} (bit_depth={bit_depth}): {path}",
                    errors,
                )
        elif chunk_type == b"tRNS":
            has_trns = True
        elif chunk_type == b"IEND":
            break

        offset = next_offset

    if not ihdr_seen:
        fail(f"PNG IHDR chunk not found in app icon: {path}", errors)
    if has_trns:
        fail(f"App icon contains a tRNS transparency chunk (alpha not allowed): {path}", errors)


def load_plist(path: Path, errors: list[str]) -> dict | None:
    if not path.is_file():
        fail(f"Missing plist file: {path}", errors)
        return None
    try:
        with path.open("rb") as fh:
            data = plistlib.load(fh)
    except Exception as exc:
        fail(f"Invalid plist {path}: {exc}", errors)
        return None
    if not isinstance(data, dict):
        fail(f"Expected dictionary root in plist: {path}", errors)
        return None
    return data


def check_info_plist(path: Path, errors: list[str], *, require_bundle_keys: bool = False) -> None:
    info = load_plist(path, errors)
    if info is None:
        return

    enc = info.get("ITSAppUsesNonExemptEncryption")
    if not isinstance(enc, bool):
        fail(
            f"{path}: ITSAppUsesNonExemptEncryption must be a boolean "
            f"(got {type(enc).__name__ if enc is not None else 'missing'})",
            errors,
        )

    if require_bundle_keys:
        for key in ("CFBundleIdentifier", "CFBundleShortVersionString", "CFBundleVersion"):
            value = info.get(key)
            if not isinstance(value, str) or not value.strip():
                fail(f"{path}: missing or empty {key}", errors)


def check_privacy_manifest(path: Path, errors: list[str]) -> None:
    manifest = load_plist(path, errors)
    if manifest is None:
        return

    if not isinstance(manifest.get("NSPrivacyTracking"), bool):
        fail(f"{path}: NSPrivacyTracking must be a boolean", errors)

    for list_key in ("NSPrivacyTrackingDomains", "NSPrivacyCollectedDataTypes", "NSPrivacyAccessedAPITypes"):
        if not isinstance(manifest.get(list_key), list):
            fail(f"{path}: {list_key} must be an array", errors)

    api_types = manifest.get("NSPrivacyAccessedAPITypes", [])
    if isinstance(api_types, list):
        for idx, entry in enumerate(api_types):
            if not isinstance(entry, dict):
                fail(f"{path}: NSPrivacyAccessedAPITypes[{idx}] must be a dictionary", errors)
                continue
            api_type = entry.get("NSPrivacyAccessedAPIType")
            reasons = entry.get("NSPrivacyAccessedAPITypeReasons")
            if not isinstance(api_type, str) or not api_type.strip():
                fail(f"{path}: NSPrivacyAccessedAPITypes[{idx}].NSPrivacyAccessedAPIType must be a non-empty string", errors)
            if not isinstance(reasons, list) or not reasons or not all(isinstance(r, str) and r.strip() for r in reasons):
                fail(
                    f"{path}: NSPrivacyAccessedAPITypes[{idx}].NSPrivacyAccessedAPITypeReasons "
                    "must be a non-empty array of strings",
                    errors,
                )


def check_archive(archive_path: Path, errors: list[str]) -> None:
    apps_dir = archive_path / "Products" / "Applications"
    if not apps_dir.is_dir():
        fail(f"Archive missing Products/Applications directory: {archive_path}", errors)
        return

    app_bundles = sorted(p for p in apps_dir.iterdir() if p.suffix == ".app" and p.is_dir())
    if not app_bundles:
        fail(f"No .app bundle found inside {apps_dir}", errors)
        return

    for app in app_bundles:
        print(f"Checking archived app bundle: {app.name}")
        check_info_plist(app / "Info.plist", errors, require_bundle_keys=True)
        check_privacy_manifest(app / "PrivacyInfo.xcprivacy", errors)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run App Store pre-flight compliance checks.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/).",
    )
    parser.add_argument(
        "--archive",
        type=Path,
        default=None,
        help="Optional .xcarchive path to verify bundled Info.plist and PrivacyInfo.xcprivacy.",
    )
    args = parser.parse_args()

    errors: list[str] = []
    if args.archive is not None:
        check_archive(args.archive, errors)
    else:
        root = args.root
        check_png_icon(
            root / "First_Apple_App" / "Assets.xcassets" / "AppIcon.appiconset" / "AppIcon.png",
            errors,
        )
        check_info_plist(root / "First_Apple_App" / "Info.plist", errors)
        check_privacy_manifest(root / "First_Apple_App" / "PrivacyInfo.xcprivacy", errors)

    if errors:
        print("Compliance check FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    scope = f"archive ({args.archive})" if args.archive is not None else "source files"
    print(f"All App Store compliance checks passed for {scope}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
