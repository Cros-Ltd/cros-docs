#!/usr/bin/env python3
"""Applies the rename map to file contents and file names.

Usage: rename.py apply <path>
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

MAP_FILE = Path(__file__).with_name("rename-map.tsv")


def load_map(path: Path = MAP_FILE) -> list[tuple[str, str]]:
    """Reads the TSV `old\\tnew`, longest first."""
    entries: list[tuple[str, str]] = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            old, new = line.split("\t")
            entries.append((old, new))
    entries.sort(key=lambda item: len(item[0]), reverse=True)
    return entries


def _rename_line(text: str, entries: list[tuple[str, str]]) -> str:
    for old, new in entries:
        text = text.replace(old, new)
    return text


def rename_text(text: str, patch: bool = False) -> str:
    """Rewrites `text` through the map. With patch=True, `From:` lines are kept."""
    entries = load_map()
    if patch:
        return "".join(
            line if line.startswith("From:") else _rename_line(line, entries)
            for line in text.splitlines(keepends=True)
        )
    return _rename_line(text, entries)


def _rewrite_file(path: Path, entries: list[tuple[str, str]]) -> None:
    try:
        raw = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return
    if path.suffix == ".patch":
        fixed = "".join(
            line if line.startswith("From:") else _rename_line(line, entries)
            for line in raw.splitlines(keepends=True)
        )
    else:
        fixed = _rename_line(raw, entries)
    if fixed != raw:
        path.write_text(fixed, encoding="utf-8")


def _rename_path(path: Path, entries: list[tuple[str, str]]) -> None:
    fixed = _rename_line(path.name, entries)
    if fixed != path.name:
        path.rename(path.parent / fixed)


def apply(root: Path) -> None:
    """Rewrites contents and names under `root` in place (skips `.git`)."""
    entries = load_map()
    root = Path(root)
    if root.is_file():
        _rewrite_file(root, entries)
        _rename_path(root, entries)
        return
    renames: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name != ".git"]
        for name in filenames:
            _rewrite_file(Path(dirpath) / name, entries)
        renames.extend(Path(dirpath) / name for name in dirnames + filenames)
    for path in sorted(renames, key=lambda p: len(p.parts), reverse=True):
        _rename_path(path, entries)


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] != "apply":
        print("usage: rename.py apply <path>", file=sys.stderr)
        return 1
    apply(Path(argv[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
