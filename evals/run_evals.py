#!/usr/bin/env python3
"""Run a plugin's functional evals and report PASS / FAIL / SKIP.

  run_evals.py --plugin .            # runs every <plugin>/evals/*.yaml

An eval file is flat `key: value` (see templates/plugin/evals/):

  name: overdue-person-is-listed
  kind: script                      # script (run now) or llm (needs a model runner)
  command: python skills/x/scripts/x.py --today 2026-12-28 --people fixtures/people.md
  expect_exit: 0                    # optional, default 0
  expect_contains: Ada Lovelace     # any key starting with expect_contains
  expect_not_contains: Traceback    # any key starting with expect_not_contains
  expect_regex: ^## Overdue         # any key starting with expect_regex (multiline)
  prompt: ...                       # llm only: what the user says to Copilot
  expect: ...                       # llm only: what a passing answer must do

`llm` evals are reported as SKIP until a model runner is configured, so the report
never overstates coverage. Exit code 1 if any script eval fails.
"""
from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from manifest import read_flat  # noqa: E402


def run_script(spec: dict[str, str], cwd: Path) -> tuple[list[str], str]:
    command = shlex.split(spec["command"])
    proc = subprocess.run(
        command, cwd=cwd, capture_output=True, text=True, timeout=int(spec.get("timeout", 120))
    )
    output = proc.stdout + proc.stderr
    failures: list[str] = []
    expected_exit = int(spec.get("expect_exit", 0))
    if proc.returncode != expected_exit:
        failures.append(f"exit code {proc.returncode}, expected {expected_exit}")
    for key, value in spec.items():
        if key.startswith("expect_contains") and value not in output:
            failures.append(f"output does not contain {value!r}")
        elif key.startswith("expect_not_contains") and value in output:
            failures.append(f"output must not contain {value!r}")
        elif key.startswith("expect_regex") and not re.search(value, output, re.MULTILINE):
            failures.append(f"output does not match /{value}/")
    return failures, output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plugin", default=".", help="plugin repository root (default: current directory)")
    parser.add_argument("--verbose", action="store_true", help="print command output for passing evals too")
    args = parser.parse_args(argv)

    root = Path(args.plugin).resolve()
    files = sorted((root / "evals").glob("*.yaml")) + sorted((root / "evals").glob("*.yml"))
    if not files:
        print(f"no evals found under {root / 'evals'}")
        return 0

    passed = failed = skipped = 0
    for path in files:
        try:
            spec = read_flat(path)
        except ValueError as exc:
            failed += 1
            print(f"FAIL  {path.name}  {exc}")
            continue
        name = spec.get("name", path.stem)
        kind = spec.get("kind", "script")
        if kind == "llm":
            skipped += 1
            print(f"SKIP  {name}  (llm eval; no model runner configured)")
            continue
        if kind != "script" or "command" not in spec:
            failed += 1
            print(f"FAIL  {name}  (kind must be `script` with a `command`, or `llm`)")
            continue
        try:
            failures, output = run_script(spec, root)
        except (subprocess.TimeoutExpired, OSError) as exc:
            failures, output = [str(exc)], ""
        if failures:
            failed += 1
            print(f"FAIL  {name}  " + "; ".join(failures))
            print("      " + output.strip().replace("\n", "\n      "))
        else:
            passed += 1
            print(f"PASS  {name}")
            if args.verbose and output.strip():
                print("      " + output.strip().replace("\n", "\n      "))

    print(f"{passed} passed, {failed} failed, {skipped} skipped (llm evals need a runner)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
