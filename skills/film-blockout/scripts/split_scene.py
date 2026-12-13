#!/usr/bin/env python3
"""split_scene: turn one-file scenes (geometry and shots in one JSON, as film 7 kept them) into the folder
standard's split form, one folder per location:

    <blockouts>/<L##>/<L##>.json     geometry (schema film-blockout/1): everything except "shots"
    <blockouts>/<L##>/cameras.json   shots (schema film-blockout-cameras/1)

  split_scene.py SCENE.json [SCENE.json ...] --blockouts 06-production/blockouts --as L01 [--as L02 ...]
  split_scene.py SCENES_DIR --blockouts 06-production/blockouts --auto    L01, L02 ... in first-shot order

The old set id goes into "sets" (the catalog set ids the location stands for) and "set"; nothing else changes,
so a render of the split form gives the same pictures as before. It refuses to write over an existing
location folder unless --force. --dry-run prints what it would write. Exit 0 done, 1 refused, 2 usage error.
Standard library; imports blockout_data.py from its own folder.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_data as B  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="one-file scene JSON files, or a folder of them")
    ap.add_argument("--blockouts", required=True, help="the film's blockouts folder (06-production/blockouts)")
    ap.add_argument("--as", dest="names", action="append", default=[], help="location id for each input, in order")
    ap.add_argument("--auto", action="store_true", help="number the locations L01, L02 ... in first-shot order")
    ap.add_argument("--force", action="store_true", help="write over an existing location folder")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    files = []
    for i in a.inputs:
        p = Path(i)
        files += sorted(p.glob("*.json")) if p.is_dir() else [p]
    scenes = [(f, json.loads(f.read_text(encoding="utf-8"))) for f in files]
    if a.auto:
        def first(sc):
            ids = [s["id"] for s in sc[1].get("shots") or []]
            return min((B.id_key(i) for i in ids), default=("~", 0, ""))
        scenes.sort(key=first)
        names = [f"L{i + 1:02d}" for i in range(len(scenes))]
    elif len(a.names) == len(scenes):
        names = a.names
    else:
        ap.error(f"{len(scenes)} scene files: pass --as once per file, or --auto")
    bad = 0
    for (f, sc), name in zip(scenes, names):
        d = Path(a.blockouts) / name
        if d.exists() and not a.force:
            print(f"refused: {d} exists (use --force)")
            bad += 1
            continue
        geo = {"schema": "film-blockout/1", "location": name}
        old = sc.get("set") or f.stem
        sets = list(sc.get("sets") or [])
        if old not in sets:
            sets.insert(0, old)
        for k, v in sc.items():
            if k in ("shots", "schema", "location"):   # --as names the location; the old name must not overwrite it
                continue
            geo[k] = v
        geo["sets"] = sets
        cams = {"schema": "film-blockout-cameras/1", "location": name, "shots": sc.get("shots") or []}
        print(f"{f.name} -> {name}/{name}.json ({len(geo.get('rooms') or [])} rooms, {len(geo.get('objects') or [])} objects) "
              f"and {name}/cameras.json ({len(cams['shots'])} shots); sets {', '.join(sets)}")
        if a.dry_run:
            continue
        d.mkdir(parents=True, exist_ok=True)
        B.write_json(d / f"{name}.json", geo, like="\n \"")
        B.write_json(d / "cameras.json", cams, like="\n \"")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
