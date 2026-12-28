#!/usr/bin/env python3
"""Render plugins.yaml as the registry table shipped inside the copilot-plugin-dev skill.

  render_registry.py            # write skills/copilot-plugin-dev/references/registry.md
  render_registry.py --check    # exit 1 if the committed file is out of date

plugins.yaml is the source of truth. The skill ships its own copy because an
installed skill cannot read the repository.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from manifest import read_registry  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "plugins.yaml"
TARGET = ROOT / "skills" / "copilot-plugin-dev" / "references" / "registry.md"
COLUMNS = ("id", "display_name", "repo", "skill_dir", "status", "notes")


def render(registry: dict) -> str:
    lines = [
        "# Plugin registry",
        "",
        "Generated from `plugins.yaml` in the factory repository by `scripts/render_registry.py`. Do not edit by hand.",
        "",
        f"Factory repository: `{registry['factory'].get('repo', '')}`",
        "",
        "| " + " | ".join(COLUMNS) + " |",
        "|" + "---|" * len(COLUMNS),
    ]
    for plugin in registry["plugins"]:
        lines.append("| " + " | ".join(plugin.get(column, "") for column in COLUMNS) + " |")
    lines += [
        "",
        "Status values: `onboarded` (uses the factory workflows), `pending-onboarding` (repository exists, not yet wired), `planned`.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    text = render(read_registry(SOURCE))
    if "--check" in argv:
        current = TARGET.read_text(encoding="utf-8") if TARGET.is_file() else ""
        if current != text:
            print(f"{TARGET.relative_to(ROOT)} is out of date; run scripts/render_registry.py")
            return 1
        print("registry.md is up to date")
        return 0
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8")
    print(TARGET.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
