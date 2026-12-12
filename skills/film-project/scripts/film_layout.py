#!/usr/bin/env python3
"""film_layout: the film folder standard as a small library, plus a path lookup on the command line.

Every film-project script finds a file through this module, never through a literal path. The standard
(numbered-v1) is templates/layout.json beside this script's folder. A film's project.json may override any key in
its own "paths" map (an older film maps its own folders that way, and lists them under "Deviations" in LAYOUT.md).

  film_layout.py <project> shotInputs          print one path, relative to the project root
  film_layout.py <project> sheetPattern --fmt group=cast id=C01
  film_layout.py <project> --list              print every key and its path
  film_layout.py --standard --list             the standard alone, without a project

Exit 0 on success, 1 when the key is unknown, 2 on a usage error. Standard library.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT_FILE = HERE.parent / "templates" / "layout.json"
_cache = {}


def standard():
    """The parsed templates/layout.json."""
    if "std" not in _cache:
        _cache["std"] = json.loads(LAYOUT_FILE.read_text(encoding="utf-8"))
    return _cache["std"]


def project_json(root):
    f = Path(root) / "project.json"
    if not f.is_file():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def paths(root=None):
    """Key to path: the standard's map, overridden by project.json "paths" when root is given."""
    out = dict(standard()["paths"])
    if root is not None:
        out.update((project_json(root).get("paths") or {}))
    return out


class Paths:
    """Paths(root).rel("catalog") -> "06-production/catalog.json"; .p("catalog") -> Path under root."""

    def __init__(self, root):
        self.root = Path(root)
        self.map = paths(self.root)

    def rel(self, key, **fmt):
        if key not in self.map:
            raise KeyError(f"unknown layout key {key!r} (see templates/layout.json paths)")
        v = self.map[key]
        return v.format(**fmt) if fmt else v

    def p(self, key, **fmt):
        return self.root / self.rel(key, **fmt)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="project root (default: .)")
    ap.add_argument("key", nargs="?", help="a key of layout.json paths, e.g. shotInputs")
    ap.add_argument("--fmt", nargs="*", default=[], metavar="NAME=VALUE", help="values for a Pattern key")
    ap.add_argument("--list", action="store_true", help="print every key and its path")
    ap.add_argument("--standard", action="store_true", help="ignore project.json; print the standard only")
    a = ap.parse_args()
    m = paths(None if a.standard else a.project)
    if a.list:
        w = max(len(k) for k in m)
        for k, v in m.items():
            print(f"{k:<{w}}  {v}")
        return 0
    if not a.key:
        ap.error("give a key or --list")
    if a.key not in m:
        print(f"unknown key: {a.key}", file=sys.stderr)
        return 1
    fmt = {}
    for kv in a.fmt:
        if "=" not in kv:
            ap.error("--fmt takes NAME=VALUE")
        k, v = kv.split("=", 1)
        fmt[k] = v
    try:
        print(m[a.key].format(**fmt) if fmt else m[a.key])
    except KeyError as e:
        ap.error(f"{a.key} needs --fmt {e.args[0]}=...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
