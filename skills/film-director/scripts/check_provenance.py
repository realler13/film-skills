#!/usr/bin/env python3
"""Check a film's shot data for provenance, labels, sources and consent.

Every shot row must say what it is (its provenance). The check fails when:

  - a shot has no provenance, or one outside the allowed values;
  - a generated or reconstructed shot has no label;
  - a real-material shot (archive, interview, photo-move) has no source id,
    or, with --sources, an id that is not in the sources log;
  - a generated or reconstructed shot shows a real person who has no consent
    record on disk;
  - a shot names a person who is not in the file's "people" table;
  - with --credits, a label kept for the credits is not in the credits file.

It warns (and fails with --strict) when a reconstruction is labelled only in the
credits, when a real-material shot names a generation tool, when a generated
shot has no tool or prompt file for the cue sheet, or when shots overlap or
leave a gap.

Shot data: a JSON file holding {"fps": 24, "people": {...}, "shots": [...]},
or just the list of shots. Fields read per shot: id, provenance, label,
labelWhere ("screen", the default, or "credits"), sourceId, people (a list of
ids from "people"), tool, promptFile, references, startFrame, endFrame
(exclusive), note. Per person: real (default true), consent (a file path
relative to the project root, in the folder standard numbered-v1
04-archive/consent/<person-id>.md).

Where the files are (the film-project folder standard, numbered-v1): the shot
data is 06-production/shots.json, the sources log 04-archive/sources.csv,
consent records 04-archive/consent/. Give the project folder instead of a file
and the script finds the shot data and the sources log itself: from the
"paths" map of project.json ("shots", "sources") when it names them, else at
the standard's paths. Given a file, the project root is --root, or else the
folder holding the shot data and then its parent (so
<project>/06-production/shots.json finds <project>/04-archive/consent/...).

Standard library only. Exit status: 0 pass, 1 failures, 2 the file could not
be read.

Examples:
  check_provenance.py .                                # the project here: shots, sources log, consent
  check_provenance.py 06-production/shots.json --root . --sources 04-archive/sources.csv --credits <credits text>
  check_provenance.py . --strict --cue-sheet 11-cut/<slug>-cut-v03-generated-material.csv
"""
import argparse
import csv
import json
import os
import sys
from pathlib import Path

REAL = ("archive", "interview", "photo-move")
MADE = ("generated-broll", "reconstruction")
ALLOWED = REAL + MADE + ("graphic",)

CUE_FIELDS = ["shot", "start_timecode", "end_timecode", "start_frame", "end_frame", "provenance", "label",
              "label_where", "tool", "prompt_file", "references", "people", "consent_records", "note"]


STANDARD = {"shots": "06-production/shots.json", "sources": "04-archive/sources.csv"}


def layout_path(project: Path, key: str) -> str:
    """A path of the folder standard (numbered-v1), overridden by project.json's "paths" map."""
    try:
        paths = json.loads((project / "project.json").read_text(encoding="utf-8")).get("paths") or {}
    except (OSError, ValueError, AttributeError):
        paths = {}
    value = paths.get(key) if isinstance(paths, dict) else None
    return value if isinstance(value, str) and value else STANDARD[key]


def text(v) -> str:
    return v.strip() if isinstance(v, str) else ""


def timecode(frame, fps) -> str:
    if not isinstance(frame, (int, float)) or not fps:
        return ""
    ms = round(frame * 1000 / fps)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def load(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {}, data
    if not isinstance(data, dict) or "shots" not in data:
        raise ValueError('expected a list of shots or an object with a "shots" key')
    shots = data["shots"]
    if isinstance(shots, dict):  # keyed by shot id
        rows = []
        for key, row in shots.items():
            if isinstance(row, dict):
                row = dict(row)
                row.setdefault("id", key)
            rows.append(row)
        shots = rows
    if not isinstance(shots, list):
        raise ValueError('"shots" must be a list, or an object keyed by shot id')
    return data, shots


def source_ids(path: Path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        return set()
    header = [c.strip().lower() for c in rows[0]]
    for name in ("id", "source id", "source_id", "sourceid"):
        if name in header:
            col = header.index(name)
            return {r[col].strip() for r in rows[1:] if len(r) > col and r[col].strip()}
    return {c.strip() for r in rows[1:] for c in r if c.strip()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shots", nargs="?", default=".",
                    help="the shot data file (JSON), or the project folder: then the shot data is "
                         "project.json paths.shots or 06-production/shots.json (default: .)")
    ap.add_argument("--root", default=None, metavar="DIR",
                    help="the project folder that consent paths are relative to (default: the project "
                         "folder when one is given, else the folder holding the shot data, then its parent)")
    ap.add_argument("--sources", metavar="CSV",
                    help="a sources log; every sourceId must be in its 'id' column (or anywhere in it, if "
                         "it has no such column). With a project folder the default is project.json "
                         "paths.sources or 04-archive/sources.csv, when that file exists")
    ap.add_argument("--credits", metavar="FILE",
                    help="the credits text; every label with labelWhere 'credits' must appear in it")
    ap.add_argument("--cue-sheet", metavar="OUT.csv",
                    help="write the generated-material cue sheet here (only when the check passes)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    ap.add_argument("--json", action="store_true", help="print the result as JSON instead of text")
    args = ap.parse_args()

    path = Path(args.shots)
    if path.is_dir():
        project = path
        path = project / layout_path(project, "shots")
        if args.root is None:
            args.root = str(project)
        if args.sources is None:
            log = project / layout_path(project, "sources")
            if log.is_file():
                args.sources = str(log)
    try:
        data, shots = load(path)
    except (OSError, ValueError) as e:
        print(f"error: cannot read {path}: {e}", file=sys.stderr)
        return 2
    here = path.resolve().parent
    roots = [Path(args.root)] if args.root else [here, here.parent]
    people = data.get("people", {}) if isinstance(data.get("people", {}), dict) else {}
    fps = data.get("fps")

    known = None
    if args.sources:
        try:
            known = source_ids(Path(args.sources))
        except OSError as e:
            print(f"error: cannot read {args.sources}: {e}", file=sys.stderr)
            return 2
    credits = None
    if args.credits:
        try:
            credits = Path(args.credits).read_text(encoding="utf-8")
        except OSError as e:
            print(f"error: cannot read {args.credits}: {e}", file=sys.stderr)
            return 2

    fails, warns = [], []
    counts = {}
    seen = set()
    cue = []
    prev_end = None
    prev_id = None

    if not shots:
        fails.append(("-", "the file holds no shots"))

    for n, shot in enumerate(shots):
        if not isinstance(shot, dict):
            fails.append((f"row {n}", "not an object"))
            continue
        sid = text(shot.get("id")) or (str(shot["id"]) if isinstance(shot.get("id"), int) else "")
        if not sid:
            sid = f"row {n}"
            fails.append((sid, "no id"))
        elif sid in seen:
            fails.append((sid, "this id appears more than once"))
        seen.add(sid)

        prov = text(shot.get("provenance"))
        if not prov:
            fails.append((sid, "no provenance (one of: " + ", ".join(ALLOWED) + ")"))
        elif prov not in ALLOWED:
            fails.append((sid, f"provenance '{prov}' is not one of: " + ", ".join(ALLOWED)))
            prov = ""
        counts[prov or "(none)"] = counts.get(prov or "(none)", 0) + 1

        start, end = shot.get("startFrame"), shot.get("endFrame")
        if isinstance(start, (int, float)) and isinstance(end, (int, float)):
            if end <= start:
                fails.append((sid, f"endFrame {end} is not after startFrame {start} (endFrame is exclusive)"))
            if prev_end is not None and start != prev_end:
                kind = "overlaps" if start < prev_end else "leaves a gap after"
                warns.append((sid, f"starts at {start} and {kind} shot {prev_id}, which ends at {prev_end}"))
            prev_end, prev_id = end, sid

        shot_people = shot.get("people") or []
        if not isinstance(shot_people, list):
            fails.append((sid, '"people" must be a list of ids'))
            shot_people = []
        consents = []
        for pid in shot_people:
            if not isinstance(pid, str):
                fails.append((sid, f'"people" must hold ids from the "people" table, not {pid!r}'))
                continue
            person = people.get(pid)
            if not isinstance(person, dict):
                fails.append((sid, f"person '{pid}' is not in the file's \"people\" table"))
                continue
            if person.get("real", True) is False:
                continue
            if prov in MADE:
                cpath = text(person.get("consent"))
                if not cpath:
                    fails.append((sid, f"generated or reconstructed shot shows real person '{pid}', "
                                       "who has no consent record"))
                else:
                    if not any((r / cpath).is_file() and (r / cpath).stat().st_size > 0 for r in roots):
                        fails.append((sid, f"consent record for '{pid}' is missing or empty: {cpath}"))
                    else:
                        consents.append(cpath)

        if prov in MADE:
            label = text(shot.get("label"))
            where = text(shot.get("labelWhere")) or "screen"
            if not label:
                fails.append((sid, f"{prov} shot has no label"))
            if where not in ("screen", "credits"):
                fails.append((sid, f"labelWhere '{where}' is not 'screen' or 'credits'"))
            elif where == "credits":
                if prov == "reconstruction":
                    warns.append((sid, "a reconstruction labelled only in the credits: label it on screen as it plays"))
                if label and credits is not None and label not in credits:
                    fails.append((sid, f"label '{label}' is not in the credits file"))
            if not text(shot.get("tool")):
                warns.append((sid, "no tool named (the cue sheet needs the model and its version)"))
            if not text(shot.get("promptFile")):
                warns.append((sid, "no promptFile (the cue sheet needs the prompt as sent)"))
            refs = shot.get("references") or []
            cue.append({
                "shot": sid,
                "start_timecode": timecode(start, fps), "end_timecode": timecode(end, fps),
                "start_frame": "" if start is None else start, "end_frame": "" if end is None else end,
                "provenance": prov, "label": label, "label_where": where,
                "tool": text(shot.get("tool")), "prompt_file": text(shot.get("promptFile")),
                "references": "; ".join(str(r) for r in refs) if isinstance(refs, list) else str(refs),
                "people": "; ".join(str(p) for p in shot_people),
                "consent_records": "; ".join(consents),
                "note": text(shot.get("note")),
            })
        elif prov in REAL:
            src = text(shot.get("sourceId"))
            if not src:
                fails.append((sid, f"{prov} shot has no sourceId"))
            elif known is not None and src not in known:
                fails.append((sid, f"sourceId '{src}' is not in the sources log"))
            if text(shot.get("tool")) or text(shot.get("promptFile")):
                warns.append((sid, f"marked {prov} but names a generation tool or prompt: "
                                   "if any pixel is generated, it is not " + prov))

    if args.strict:
        fails += warns
        warns = []

    wrote = None
    if args.cue_sheet and not fails:
        out = Path(args.cue_sheet)
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name(out.name + ".part")
        with open(part, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CUE_FIELDS)
            w.writeheader()
            w.writerows(cue)
        os.replace(part, out)
        wrote = str(out)

    if args.json:
        print(json.dumps({
            "file": str(path), "shots": len(shots), "byProvenance": counts,
            "failures": [{"shot": s, "problem": p} for s, p in fails],
            "warnings": [{"shot": s, "problem": p} for s, p in warns],
            "cueSheet": wrote, "pass": not fails,
        }, indent=2, ensure_ascii=False))
    else:
        print(f"{path}: {len(shots)} shots  " + "  ".join(f"{k} {v}" for k, v in sorted(counts.items())))
        for s, p in fails:
            print(f"FAIL  {s}: {p}")
        for s, p in warns:
            print(f"warn  {s}: {p}")
        if wrote:
            print(f"cue sheet: {wrote} ({len(cue)} rows)")
        elif args.cue_sheet:
            print("cue sheet not written: fix the failures first")
        print("PASS" if not fails else f"FAILED: {len(fails)} problem(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
