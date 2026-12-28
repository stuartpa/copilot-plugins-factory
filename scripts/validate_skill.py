#!/usr/bin/env python3
"""Validate a Microsoft 365 Copilot skill folder or built ZIP against the factory rules.

Usage:
  validate_skill.py --skill skills/<name> [--manifest plugin.yaml] [--denylist terms.txt]
  validate_skill.py --zip dist/<name>-<version>.zip [--manifest plugin.yaml]

Rules (each one is a failure that has actually happened in daily use):
  E1  SKILL.md is at the root of the package
  E2  SKILL.md starts with YAML front matter that has `name` and `description`
  E3  name is lowercase kebab-case and equals the skill folder name
  E4  description is present (warning above 1024 characters)
  E5  no personal or tenant data: email addresses, SharePoint/OneDrive/Teams deep links,
      denylisted terms (--denylist file and/or FACTORY_DENYLIST="term a,term b")
  E6  no junk in the package: __pycache__, .pyc, .DS_Store, .git
  E7  agents/ui_metadata.yaml, if present, has interface.display_name and short_description
  E8  plugin.yaml name matches, version is MAJOR.MINOR.PATCH and has a CHANGELOG.md section
  E9  SKILL.md states `Plugin version: <version>` so an installed skill can report its version

Exit code 0 when there are no errors. Warnings never fail the build.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_flat  # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
TENANT_URL_PATTERNS = (
    r"sharepoint(-df)?\.com",
    r"1drv\.ms",
    r"onedrive\.live\.com",
    r"teams\.microsoft\.com/l/",
)
JUNK_PARTS = {"__pycache__", ".DS_Store", ".git"}
JUNK_SUFFIXES = (".pyc", ".pyo")
TEXT_SUFFIXES = {".md", ".txt", ".yaml", ".yml", ".json", ".py", ".ps1", ".sh", ".csv", ".toml", ".cfg", ".ini"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    @property
    def ok(self) -> bool:
        return not self.errors

    def render(self) -> str:
        lines = [f"ERROR {m}" for m in self.errors] + [f"WARN  {m}" for m in self.warnings]
        lines.append(f"{len(self.errors)} error(s), {len(self.warnings)} warning(s)")
        return "\n".join(lines)


def parse_front_matter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            data[match.group(1)] = match.group(2).strip().strip("\"'")
    return data


def load_denylist(path: str | None) -> list[str]:
    terms: list[str] = []
    if path:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                terms.append(line.lower())
    env = os.environ.get("FACTORY_DENYLIST", "")
    terms += [t.strip().lower() for t in env.split(",") if t.strip()]
    return sorted(set(terms))


def files_from_dir(skill_dir: Path) -> dict[str, bytes]:
    return {
        path.relative_to(skill_dir).as_posix(): path.read_bytes()
        for path in sorted(skill_dir.rglob("*"))
        if path.is_file()
    }


def files_from_zip(zip_path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(zip_path) as archive:
        return {info.filename: archive.read(info) for info in archive.infolist() if not info.is_dir()}


def validate_package(
    files: dict[str, bytes], skill_name: str | None, denylist: list[str], report: Report
) -> tuple[str | None, str | None]:
    """Apply E1-E7. Returns (SKILL.md text, front matter name) when SKILL.md exists."""
    if "SKILL.md" not in files:
        nested = [f for f in files if f.endswith("/SKILL.md")]
        hint = (
            f" (found {nested[0]!r}; zip the contents of the skill folder, not the folder itself)"
            if nested
            else ""
        )
        report.error("E1 SKILL.md must be at the root of the package" + hint)
        return None, None

    text = files["SKILL.md"].decode("utf-8", errors="replace")
    front_matter = parse_front_matter(text)
    fm_name: str | None = None
    if front_matter is None:
        report.error("E2 SKILL.md must start with YAML front matter delimited by `---` lines")
    else:
        fm_name = front_matter.get("name", "") or None
        description = front_matter.get("description", "")
        if not fm_name:
            report.error("E2 front matter has no `name`")
        elif not NAME_RE.match(fm_name):
            report.error(f"E3 name {fm_name!r} must be lowercase kebab-case (a-z, 0-9, single hyphens)")
        elif skill_name and fm_name != skill_name:
            report.error(f"E3 name {fm_name!r} must equal the skill folder name {skill_name!r}")
        if not description:
            report.error("E2 front matter has no `description`")
        elif len(description) > 1024:
            report.warn(f"E4 description is {len(description)} characters; keep it under 1024")

    for rel in files:
        if set(rel.split("/")) & JUNK_PARTS or rel.endswith(JUNK_SUFFIXES):
            report.error(f"E6 junk file in package: {rel}")

    for rel, data in files.items():
        if Path(rel).suffix.lower() not in TEXT_SUFFIXES:
            continue
        content = data.decode("utf-8", errors="replace")
        for match in EMAIL_RE.finditer(content):
            report.error(f"E5 {rel}: contains an email address ({match.group(0)})")
        for pattern in TENANT_URL_PATTERNS:
            if re.search(pattern, content, re.IGNORECASE):
                report.error(f"E5 {rel}: contains a tenant URL matching /{pattern}/")
        lowered = content.lower()
        for term in denylist:
            if term in lowered:
                report.error(f"E5 {rel}: contains denylisted term {term!r}")

    ui_metadata = files.get("agents/ui_metadata.yaml")
    if ui_metadata is not None:
        content = ui_metadata.decode("utf-8", errors="replace")
        for key in ("display_name", "short_description"):
            if not re.search(rf"^\s+{key}:\s*\S", content, re.MULTILINE):
                report.error(f"E7 agents/ui_metadata.yaml is missing interface.{key}")

    return text, fm_name


def validate_manifest(
    manifest_path: Path, skill_name: str | None, skill_text: str | None, report: Report
) -> None:
    """Apply E8-E9 using plugin.yaml and the CHANGELOG.md next to it."""
    if not manifest_path.is_file():
        report.error(f"E8 manifest {manifest_path} not found")
        return
    try:
        manifest = read_flat(manifest_path)
    except ValueError as exc:
        report.error(f"E8 {exc}")
        return
    name = manifest.get("name", "")
    version = manifest.get("version", "")
    if skill_name and name != skill_name:
        report.error(f"E8 plugin.yaml name {name!r} must equal the skill name {skill_name!r}")
    if not SEMVER_RE.match(version):
        report.error(f"E8 plugin.yaml version {version!r} must be MAJOR.MINOR.PATCH")
        return
    changelog = manifest_path.parent / "CHANGELOG.md"
    if changelog.is_file():
        heading = rf"^##\s+\[?v?{re.escape(version)}\]?\b"
        if not re.search(heading, changelog.read_text(encoding="utf-8"), re.MULTILINE):
            report.error(f"E8 CHANGELOG.md has no `## {version}` section")
    else:
        report.warn("E8 no CHANGELOG.md next to plugin.yaml")
    if skill_text is not None and not re.search(
        rf"plugin version:\s*{re.escape(version)}\b", skill_text, re.IGNORECASE
    ):
        report.error(f"E9 SKILL.md must contain `Plugin version: {version}`")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--skill", help="skill folder containing SKILL.md")
    source.add_argument("--zip", help="built skill package")
    parser.add_argument("--manifest", help="plugin.yaml to cross-check (name, version, changelog)")
    parser.add_argument("--denylist", help="file of terms that must not appear, one per line")
    args = parser.parse_args(argv)

    report = Report()
    denylist = load_denylist(args.denylist)
    if args.skill:
        skill_dir = Path(args.skill)
        if not skill_dir.is_dir():
            report.error(f"E1 {skill_dir} is not a directory")
            print(report.render())
            return 1
        skill_name: str | None = skill_dir.name
        files = files_from_dir(skill_dir)
    else:
        skill_name = None
        files = files_from_zip(Path(args.zip))

    text, fm_name = validate_package(files, skill_name, denylist, report)
    if args.manifest:
        validate_manifest(Path(args.manifest), skill_name or fm_name, text, report)
    print(report.render())
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
