#!/usr/bin/env python3
"""Rebrand this SwiftUI template for a new iOS app (stdlib only).

Updates:
  - First_Apple_App.xcodeproj/project.pbxproj
      * INFOPLIST_KEY_CFBundleDisplayName
      * PRODUCT_BUNDLE_IDENTIFIER (app + test target)
      * MARKETING_VERSION / CURRENT_PROJECT_VERSION (optional)
      * DEVELOPMENT_TEAM (optional)
  - First_Apple_App/ChecklistStore.swift (defaultKey)
  - First_Apple_App/ContentView.swift (hardcoded app name in AboutView, if present)
  - docs/index.html & docs/privacy.html (app name, contact link/email, removes template note)

Supports --dry-run to preview changes without modifying files.
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

BUNDLE_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*(\.[A-Za-z0-9-]+){2,}$")
VERSION_RE = re.compile(r"^\d+\.\d+(\.\d+)?$")
TEAM_ID_RE = re.compile(r"^[A-Z0-9]{10}$")


def validate_args(args: argparse.Namespace) -> list[str]:
    errors: list[str] = []
    if not args.name.strip():
        errors.append("--name must not be empty.")
    if not BUNDLE_ID_RE.match(args.bundle_id):
        errors.append(
            f"--bundle-id '{args.bundle_id}' must be reverse-DNS with at least 3 segments "
            "(e.g., com.example.MyApp)."
        )
    if args.version is not None and not VERSION_RE.match(args.version):
        errors.append(f"--version '{args.version}' must look like 1.0 or 1.0.0.")
    if args.build is not None and (not args.build.isdigit() or int(args.build) < 1):
        errors.append(f"--build '{args.build}' must be a positive integer.")
    if args.team_id is not None and not TEAM_ID_RE.match(args.team_id):
        errors.append(f"--team-id '{args.team_id}' must be a 10-character uppercase alphanumeric ID.")
    if args.support_url is not None and not args.support_url.startswith(("https://", "http://")):
        errors.append(f"--support-url '{args.support_url}' must start with https:// or http://.")
    if args.contact_email is not None and "@" not in args.contact_email:
        errors.append(f"--contact-email '{args.contact_email}' must look like an email address.")
    return errors


def pbx_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def update_pbxproj(
    path: Path,
    *,
    name: str,
    bundle_id: str,
    version: str | None,
    build: str | None,
    team_id: str | None,
) -> tuple[str, list[str]]:
    text = path.read_text(encoding="utf-8")
    changes: list[str] = []

    escaped_name = pbx_escape(name)
    new_text, count = re.subn(
        r'(INFOPLIST_KEY_CFBundleDisplayName\s*=\s*)"[^"]*";',
        lambda m: f'{m.group(1)}"{escaped_name}";',
        text,
    )
    if count:
        changes.append(f'INFOPLIST_KEY_CFBundleDisplayName -> "{escaped_name}" ({count}x)')
        text = new_text

    # Update app target bundle ID (leaving the Tests target suffix intact)
    old_app_match = re.search(
        r'PRODUCT_BUNDLE_IDENTIFIER\s*=\s*([^;\s]+);',
        text,
    )
    if old_app_match:
        old_id = old_app_match.group(1)
        if old_id.endswith("Tests"):
            old_base = old_id[:-5]
        else:
            old_base = old_id
        new_text, app_count = re.subn(
            rf'(PRODUCT_BUNDLE_IDENTIFIER\s*=\s*){re.escape(old_base)};',
            lambda m: f"{m.group(1)}{bundle_id};",
            text,
        )
        new_text, test_count = re.subn(
            rf'(PRODUCT_BUNDLE_IDENTIFIER\s*=\s*){re.escape(old_base)}Tests;',
            lambda m: f"{m.group(1)}{bundle_id}Tests;",
            new_text,
        )
        if app_count or test_count:
            changes.append(
                f"PRODUCT_BUNDLE_IDENTIFIER -> {bundle_id} ({app_count}x app, {test_count}x tests)"
            )
            text = new_text

    if version is not None:
        new_text, count = re.subn(
            r'(MARKETING_VERSION\s*=\s*)[^;\s]+;',
            lambda m: f"{m.group(1)}{version};",
            text,
        )
        if count:
            changes.append(f"MARKETING_VERSION -> {version} ({count}x)")
            text = new_text

    if build is not None:
        new_text, count = re.subn(
            r'(CURRENT_PROJECT_VERSION\s*=\s*)[^;\s]+;',
            lambda m: f"{m.group(1)}{build};",
            text,
        )
        if count:
            changes.append(f"CURRENT_PROJECT_VERSION -> {build} ({count}x)")
            text = new_text

    if team_id is not None:
        new_text, count = re.subn(
            r'(DEVELOPMENT_TEAM\s*=\s*)"?[^";]*"?;',
            lambda m: f"{m.group(1)}{team_id};",
            text,
        )
        if count:
            changes.append(f"DEVELOPMENT_TEAM -> {team_id} ({count}x)")
            text = new_text

    return text, changes


def update_checklist_store(path: Path, bundle_id: str) -> tuple[str, list[str]]:
    text = path.read_text(encoding="utf-8")
    changes: list[str] = []
    new_key = f"{bundle_id}.items"
    new_text, count = re.subn(
        r'(static let defaultKey\s*=\s*)"[^"]*"',
        lambda m: f'{m.group(1)}"{new_key}"',
        text,
    )
    if count:
        changes.append(f'ChecklistStore.defaultKey -> "{new_key}" ({count}x)')
        text = new_text
    return text, changes


def update_content_view(path: Path, name: str, old_name: str | None) -> tuple[str, list[str]]:
    text = path.read_text(encoding="utf-8")
    changes: list[str] = []
    safe_name = name.replace("\\", "\\\\").replace('"', '\\"')
    if old_name:
        new_text, count = re.subn(
            rf'(LabeledContent\("Name",\s*value:\s*)"{re.escape(old_name)}"\)',
            lambda m: f'{m.group(1)}"{safe_name}")',
            text,
        )
        if count:
            changes.append(f'AboutView Name -> "{safe_name}" ({count}x)')
            text = new_text
    return text, changes


def build_contact_html(support_url: str | None, contact_email: str | None) -> str | None:
    if contact_email:
        esc = html.escape(contact_email)
        return f'<a href="mailto:{esc}">{esc}</a>'
    if support_url:
        esc = html.escape(support_url)
        label = html.escape(support_url.removeprefix("https://").removeprefix("http://"))
        return f'<a href="{esc}">{label}</a>'
    return None


def update_docs_page(
    path: Path,
    *,
    name: str,
    old_name: str | None,
    contact_html: str | None,
    effective_date: str | None,
    is_index: bool,
) -> tuple[str, list[str]]:
    text = path.read_text(encoding="utf-8")
    changes: list[str] = []
    esc_name = html.escape(name)

    if old_name and old_name != name:
        count = text.count(html.escape(old_name))
        if count:
            text = text.replace(html.escape(old_name), esc_name)
            changes.append(f'Replaced "{old_name}" -> "{name}" ({count}x)')

    if contact_html:
        new_text, count = re.subn(
            r'<a href="https://github\.com/ctmillaz/First_Apple_App/issues">[^<]*</a>',
            lambda _m: contact_html,
            text,
        )
        if count:
            changes.append(f"Updated contact link ({count}x)")
            text = new_text

    if effective_date and not is_index:
        new_text, count = re.subn(
            r"(Effective\s+)[^<]+",
            lambda m: f"{m.group(1)}{html.escape(effective_date)}",
            text,
        )
        if count:
            changes.append(f"Updated effective date -> {effective_date}")
            text = new_text

    if is_index:
        new_text, count = re.subn(
            r"\s*<footer>\s*Replace the contact details above[^<]*</footer>\s*",
            "\n",
            text,
            flags=re.DOTALL,
        )
        if count:
            changes.append("Removed template reminder footer")
            text = new_text

    return text, changes


def detect_current_display_name(pbxproj_path: Path) -> str | None:
    text = pbxproj_path.read_text(encoding="utf-8")
    match = re.search(r'INFOPLIST_KEY_CFBundleDisplayName\s*=\s*"([^"]*)";', text)
    return match.group(1) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rebrand the First_Apple_App SwiftUI template for a new iPhone app."
    )
    parser.add_argument("--name", required=True, help='App display name (e.g., "Habit Note").')
    parser.add_argument(
        "--bundle-id",
        required=True,
        help="Reverse-DNS bundle identifier (e.g., com.example.HabitNote).",
    )
    parser.add_argument("--version", default=None, help="MARKETING_VERSION (e.g., 1.0).")
    parser.add_argument("--build", default=None, help="CURRENT_PROJECT_VERSION (e.g., 1).")
    parser.add_argument("--team-id", default=None, help="10-char Apple Developer DEVELOPMENT_TEAM.")
    parser.add_argument("--support-url", default=None, help="Support URL for docs pages.")
    parser.add_argument("--contact-email", default=None, help="Support contact email for docs pages.")
    parser.add_argument("--effective-date", default=None, help="Privacy policy effective date.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing files.")
    args = parser.parse_args()

    errors = validate_args(args)
    if errors:
        print("Invalid arguments:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    root: Path = args.root
    pbxproj = root / "First_Apple_App.xcodeproj" / "project.pbxproj"
    store_file = root / "First_Apple_App" / "ChecklistStore.swift"
    content_view = root / "First_Apple_App" / "ContentView.swift"
    docs_index = root / "docs" / "index.html"
    docs_privacy = root / "docs" / "privacy.html"

    old_name = detect_current_display_name(pbxproj) if pbxproj.is_file() else None
    contact_html = build_contact_html(args.support_url, args.contact_email)

    planned: list[tuple[Path, str, list[str]]] = []

    if pbxproj.is_file():
        updated, changes = update_pbxproj(
            pbxproj,
            name=args.name,
            bundle_id=args.bundle_id,
            version=args.version,
            build=args.build,
            team_id=args.team_id,
        )
        if changes:
            planned.append((pbxproj, updated, changes))

    if store_file.is_file():
        updated, changes = update_checklist_store(store_file, args.bundle_id)
        if changes:
            planned.append((store_file, updated, changes))

    if content_view.is_file():
        updated, changes = update_content_view(content_view, args.name, old_name)
        if changes:
            planned.append((content_view, updated, changes))

    for doc_path, is_index in ((docs_index, True), (docs_privacy, False)):
        if doc_path.is_file():
            updated, changes = update_docs_page(
                doc_path,
                name=args.name,
                old_name=old_name,
                contact_html=contact_html,
                effective_date=args.effective_date,
                is_index=is_index,
            )
            if changes:
                planned.append((doc_path, updated, changes))

    if not planned:
        print("No matching template fields needed updating.")
        return 0

    mode = "DRY RUN — would update" if args.dry_run else "Updated"
    print(f"{mode} {len(planned)} file(s):")
    for path, content, changes in planned:
        rel = path.relative_to(root) if path.is_relative_to(root) else path
        print(f"  {rel}:")
        for change in changes:
            print(f"    - {change}")
        if not args.dry_run:
            path.write_text(content, encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
