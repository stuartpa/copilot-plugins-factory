#!/usr/bin/env python3
"""Print the CHANGELOG.md section for one version (used as GitHub release notes).

  changelog_section.py CHANGELOG.md 0.1.0

Headings are `## 0.1.0 ...`, `## [0.1.0] ...` or `## v0.1.0 ...`. Exit 1 if absent.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HEADING = re.compile(r"^##\s+\[?v?(\d+\.\d+\.\d+)\]?\b")


def section(text: str, version: str) -> str | None:
    body: list[str] = []
    capturing = found = False
    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            if capturing:
                break
            capturing = found = match.group(1) == version
            continue
        if capturing:
            body.append(line)
    return "\n".join(body).strip() if found else None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print(__doc__)
        return 2
    body = section(Path(argv[0]).read_text(encoding="utf-8"), argv[1])
    if body is None:
        print(f"no section for {argv[1]} in {argv[0]}", file=sys.stderr)
        return 1
    print(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
