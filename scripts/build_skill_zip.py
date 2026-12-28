#!/usr/bin/env python3
"""Build a Copilot skill package: a ZIP with SKILL.md at the archive root.

  build_skill_zip.py --skill skills/<name> [--manifest plugin.yaml] [--out-dir dist | --out file.zip]

The archive is named <name>-<version>.zip when a manifest is given, else <folder>.zip.
Excludes __pycache__, *.pyc, .DS_Store and .git. Entries are written in sorted order
with a fixed timestamp, so identical inputs produce identical bytes.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_flat  # noqa: E402

EXCLUDED_DIRS = {"__pycache__", ".git", ".pytest_cache"}
EXCLUDED_FILES = {".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}
FIXED_TIME = (2000, 1, 1, 0, 0, 0)


def package_files(skill_dir: Path):
    for path in sorted(skill_dir.rglob("*")):
        rel = path.relative_to(skill_dir)
        if not path.is_file() or set(rel.parts[:-1]) & EXCLUDED_DIRS:
            continue
        if path.name in EXCLUDED_FILES or path.suffix in EXCLUDED_SUFFIXES:
            continue
        yield path, rel.as_posix()


def build(skill_dir: Path, out: Path) -> Path:
    if not (skill_dir / "SKILL.md").is_file():
        raise SystemExit(f"{skill_dir} has no SKILL.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, arcname in package_files(skill_dir):
            info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skill", required=True, help="skill folder containing SKILL.md")
    parser.add_argument("--manifest", help="plugin.yaml; names the archive <name>-<version>.zip")
    parser.add_argument("--out-dir", default="dist", help="output folder (default dist)")
    parser.add_argument("--out", help="explicit output path; overrides --out-dir and naming")
    args = parser.parse_args(argv)

    skill_dir = Path(args.skill)
    if args.out:
        out = Path(args.out)
    else:
        if args.manifest:
            manifest = read_flat(args.manifest)
            stem = f"{manifest['name']}-{manifest['version']}"
        else:
            stem = skill_dir.name
        out = Path(args.out_dir) / f"{stem}.zip"
    print(build(skill_dir, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
