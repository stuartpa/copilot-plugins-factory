"""Readers for the factory's deliberately small manifest formats (stdlib only).

plugin.yaml   flat `key: value` pairs, one per line.
plugins.yaml  a `factory:` mapping and a `plugins:` list of flat mappings.

These are a strict subset of YAML on purpose: no nesting beyond the above, no
multi-line values, no anchors. Anything else is an error, so a manifest cannot
silently mean something different to a real YAML parser.
"""
from __future__ import annotations

import re
from pathlib import Path

_KV = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*?))?\s*$")


def _uncomment(line: str) -> str:
    quoted = re.match(r"""^\s*(?:-\s+)?[A-Za-z_][\w-]*:\s*(["']).*?\1(?=\s*(?:#|$))""", line)
    if quoted:
        return quoted.group()
    return re.sub(r"(^|\s)#.*$", "", line).rstrip()


def _unquote(value: str | None) -> str:
    value = (value or "").strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def read_flat(path: str | Path) -> dict[str, str]:
    """Read a flat `key: value` file such as plugin.yaml."""
    data: dict[str, str] = {}
    for lineno, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = _uncomment(raw)
        if not line.strip():
            continue
        match = _KV.match(line)
        if line[0].isspace() or match is None or match.group(2) is None:
            raise ValueError(f"{path}:{lineno}: expected `key: value`, got {raw!r}")
        data[match.group(1)] = _unquote(match.group(2))
    return data


def read_registry(path: str | Path) -> dict:
    """Read plugins.yaml -> {"factory": {...}, "plugins": [{...}, ...]}."""
    out: dict = {"factory": {}, "plugins": []}
    section: str | None = None
    current: dict[str, str] | None = None
    for lineno, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = _uncomment(raw)
        if not line.strip():
            continue
        where = f"{path}:{lineno}"
        if not line[0].isspace():
            match = _KV.match(line)
            if match is None or match.group(2):
                raise ValueError(f"{where}: expected a section header such as `plugins:`")
            section = match.group(1)
            if section not in out:
                raise ValueError(f"{where}: unknown section {section!r}; expected factory or plugins")
            current = None
            continue
        body = line.strip()
        if section == "plugins" and body.startswith("- "):
            current = {}
            out["plugins"].append(current)
            body = body[2:].strip()
        target = out["factory"] if section == "factory" else current
        match = _KV.match(body)
        if section is None or target is None or match is None or match.group(2) is None:
            raise ValueError(f"{where}: expected `key: value`, got {raw!r}")
        target[match.group(1)] = _unquote(match.group(2))
    return out
