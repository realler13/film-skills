#!/usr/bin/env python3
"""apply_review: write the director's location review back into the blockout scene files.

The editor never writes files. The director exports camera choices as JSON (schema
film-blockout-review/1; an older schema name is read too) and this script applies them:

  python3 scripts/apply_review.py EXPORT.json [PROJECT] --dry-run
  python3 scripts/apply_review.py EXPORT.json [PROJECT] --no-render --no-page

Use both flags where there is no display (an agent's sandbox): without them the script renders in Chromium
and rebuilds locations.html. The lead then renders and rebuilds the page.

For every shot in the export:
  - it REFUSES the shot (changes nothing for it) when the export's cameraFrom, the scene camera when the page was
    built, no longer matches the camera in the scene file (2 mm on pos and target, 0.5 mm focal, 0.05 degree
    roll): somebody changed the camera since, and the director judged a different picture. Rebuild the page and
    ask again. A shot that is not in any scene file is refused too.
  - a saved camera replaces the scene camera; the replaced camera goes into the shot's "history" list.
  - the verdict (right, wrong), the quick answer and the note go into the shot's "review" block, with the export's
    file name and time. "cameraApproved" holds the camera the director said right to; check_cameras.py compares it
    with the current camera, so an approval does not survive a later camera change.
  - an answer whose id is another shot (for example "S070-ALT" on S070: use the other camera) is recorded but not
    acted on: the script lists it under "needs a decision" for the lead to resolve before a new review.
  - a shot already applied from the same export is skipped, so running it twice changes nothing.
Geometry is never touched. Each file is written beside itself and renamed into place, keeping its indent.

Then it saves the export, unedited, as <reviews>/LOCATIONS-YYYYMMDD-HHMM.json (unless it already lives in the
reviews folder). It adds a suffix on a name collision and writes <reviews>/<name>-applied.md (applied, refused with the reason,
needs a decision, a line for DECISIONS.md). Paths come from the film's project.json "paths" (blockouts,
productionReviews), else 06-production/blockouts and 06-production/reviews.

Exit 0 when every shot applied or was skipped, 1 when at least one was refused, 2 on a usage error, 3 when a
render or the page build failed. Standard library only; this file stands alone so it can be copied into a film. Without --no-render it runs
node render.mjs (Node, playwright-core and Chromium); without --no-page it runs build_page.py.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# A copy kept inside one film sets LOCAL so it runs with no arguments besides the export. Paths are relative to
# this file's folder; {location} and {shot} are filled in. None: the film-blockout skill's own defaults.
LOCAL = None

SCHEMAS = ("film-blockout-review/1", "human-blockout-review/1")
DEFAULT_PATHS = {"blockouts": "06-production/blockouts", "productionReviews": "06-production/reviews"}


def find_project(start):
    d = Path(start).resolve()
    for p in [d, *d.parents]:
        if (p / "project.json").is_file():
            return p
    return None


def cam_same(a, b, pos=2e-3, focal=0.5, roll=0.05):
    if not a or not b:
        return False
    try:
        if any(abs(x - y) > pos for x, y in zip(a["pos"], b["pos"])) or any(
                abs(x - y) > pos for x, y in zip(a["target"], b["target"])):
            return False
        if abs(a["focal"] - b["focal"]) > focal or abs((a.get("roll") or 0) - (b.get("roll") or 0)) > roll:
            return False
        if a.get("up") and b.get("up") and any(abs(x - y) > 1e-3 for x, y in zip(a["up"], b["up"])):
            return False
    except (KeyError, TypeError):
        return False
    return True


def indent_of(text):
    m = re.search(r"\n( +)\"", text)
    return len(m.group(1)) if m else 1


def write_json(path, obj, indent):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


class Source:
    """One scene file that holds shots: a cameras.json (split form) or a one-file scene."""

    def __init__(self, path, location):
        self.path, self.location = path, location
        self.text = path.read_text(encoding="utf-8")
        self.doc = json.loads(self.text)
        self.indent = indent_of(self.text)
        self.dirty = False


def load_sources(blockouts=None, scenes=None):
    out = []
    if scenes:
        for f in sorted(Path(scenes).glob("*.json")):
            out.append(Source(f, f.stem))
    else:
        for d in sorted(p for p in Path(blockouts).iterdir() if p.is_dir() and p.name != "out"):
            if (d / f"{d.name}.json").is_file() and (d / "cameras.json").is_file():
                out.append(Source(d / "cameras.json", d.name))
    return out


def stamp(iso):
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)", iso or "")
    if m:
        return "".join(m.groups()[:3]) + "-" + "".join(m.groups()[3:])
    return datetime.datetime.now().strftime("%Y%m%d-%H%M")


def fmt_cam(c):
    if not c:
        return "none"
    p, t = c.get("pos", []), c.get("target", [])
    return (f"pos {', '.join(f'{v:.2f}' for v in p)} · target {', '.join(f'{v:.2f}' for v in t)} · "
            f"{c.get('focal')} mm" + (f" · roll {c['roll']}" if c.get("roll") else ""))


def clean_cam(c):
    out = {"pos": [float(v) for v in c["pos"]], "target": [float(v) for v in c["target"]], "focal": c["focal"]}
    if c.get("roll"):
        out["roll"] = c["roll"]
    if c.get("up"):
        out["up"] = c["up"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export", help="the director's export JSON (Download or Copy from the review page)")
    ap.add_argument("project", nargs="?", help="film project root (default: the folder holding project.json above here)")
    ap.add_argument("--blockouts", help="blockouts folder with <L##>/cameras.json (default: project.json paths.blockouts)")
    ap.add_argument("--scenes", help="a folder of one-file scenes (shots inside) instead of the split form")
    ap.add_argument("--reviews", help="where the export copy and the summary go (default: paths.productionReviews)")
    ap.add_argument("--dry-run", action="store_true", help="print what would change; write nothing")
    ap.add_argument("--no-render", action="store_true", help="do not re-render the shots whose camera changed")
    ap.add_argument("--no-page", action="store_true", help="do not rebuild the review page")
    a = ap.parse_args()

    render_cmd = ["node", str(HERE / "render.mjs"), "{location}", "--shot", "{shot}"]
    page_cmd = [sys.executable, str(HERE / "build_page.py")]
    cwd = None
    root = None
    if LOCAL:
        a.scenes = a.scenes or str(HERE / LOCAL["scenes"])
        a.reviews = a.reviews or str(HERE / LOCAL["reviews"])
        render_cmd, page_cmd, cwd = LOCAL["render"], LOCAL["page"], str(HERE / LOCAL.get("cwd", "."))
    else:
        root = Path(a.project).resolve() if a.project else find_project(Path.cwd())
        paths = dict(DEFAULT_PATHS)
        if root and (root / "project.json").is_file():
            try:
                paths.update(json.loads((root / "project.json").read_text(encoding="utf-8")).get("paths") or {})
            except ValueError:
                pass
        if not (a.blockouts or a.scenes):
            if not root:
                ap.error("no project.json found: pass PROJECT, --blockouts or --scenes")
            a.blockouts = str(root / paths["blockouts"])
        if not a.reviews:
            if not root:
                ap.error("pass --reviews outside a film project")
            a.reviews = str(root / paths["productionReviews"])
        if root:
            render_cmd += ["--project", str(root)]
            page_cmd += [str(root)]
        if a.blockouts and not a.scenes:   # a blockouts folder outside the default must reach both rebuilds
            render_cmd += ["--blockouts", a.blockouts]
            page_cmd += ["--blockouts", a.blockouts]
        if a.scenes:
            render_cmd += ["--scenes", a.scenes, "--out", str(Path(a.scenes).parent / "renders")]
            page_cmd = None  # no film page for loose one-file scenes
        elif not root:
            page_cmd = None  # outside a project build_page.py needs --out: run it by hand (said after the summary)
        cwd = str(root) if root else None

    exp_path = Path(a.export).resolve()
    try:
        exp = json.loads(exp_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read the export: {e}", file=sys.stderr)
        return 2
    if exp.get("schema") not in SCHEMAS or not isinstance(exp.get("shots"), list):
        print(f"not a blockout review export (schema {exp.get('schema')!r}; want {' or '.join(SCHEMAS)})", file=sys.stderr)
        return 2
    sources = load_sources(a.blockouts, a.scenes)
    if not sources:
        print(f"no scene files found in {a.scenes or a.blockouts}", file=sys.stderr)
        return 2
    index = {}
    for src in sources:
        for sh in src.doc.get("shots") or []:
            index.setdefault(sh.get("id"), []).append((src, sh))

    reviews = Path(a.reviews)
    name = f"LOCATIONS-{stamp(exp.get('exported'))}"
    in_reviews = exp_path.parent == reviews.resolve()
    kept = exp_path if in_reviews else reviews / f"{name}.json"
    if in_reviews:
        name = exp_path.stem
    if not in_reviews and kept.exists() and kept.read_bytes() != exp_path.read_bytes():
        # Two exports in one minute must not share an approval id or a summary.
        suffix = 2
        while True:
            kept = reviews / f"{name}-{suffix}.json"
            if not kept.exists() or kept.read_bytes() == exp_path.read_bytes():
                name = kept.stem
                break
            suffix += 1
    today = datetime.date.today().isoformat()
    applied, refused, skipped, decide, rerender = [], [], [], [], []

    for e in exp["shots"]:
        sid = e.get("shot")
        hits = index.get(sid) or []
        if len(hits) != 1:
            refused.append((sid, e, "not in any scene file" if not hits else "in more than one scene file"))
            continue
        src, sh = hits[0]
        cur = sh.get("camera")
        rv = sh.get("review") or {}
        if (not e.get("verdict") and not (e.get("note") or "").strip() and not e.get("camera")
                and (e.get("answer") or {}).get("byDefault")):
            # an untouched shot carries only its pre-ticked default: it must not overwrite an earlier review
            skipped.append((sid, src.location, "untouched: only the pre-ticked default"))
            continue
        new = e.get("camera")
        if rv.get("export") == name and (not new or cam_same(new, cur)):
            skipped.append((sid, src.location, "already applied from this export"))
            continue
        if not e.get("cameraFrom"):
            refused.append((sid, e, "the export has no cameraFrom for it"))
            continue
        if not cam_same(e["cameraFrom"], cur):
            refused.append((sid, e, f"camera changed in {src.path.name} since the page was built "
                                    f"(page: {fmt_cam(e['cameraFrom'])}; file now: {fmt_cam(cur)})"))
            continue
        changed = bool(new) and not cam_same(new, cur)
        hist = sh.setdefault("history", [])
        if rv:
            hist.append({"at": today, "review": rv})
        if changed:
            hist.append({"at": today, "camera": cur, "replacedBy": f"director's camera, {name}"})
            sh["camera"] = clean_cam(new)
            rerender.append((src.location, sid))
        ans = e.get("answer")
        if ans and ans.get("byDefault") and (rv.get("answer") or {}).get("id") and not (rv.get("answer") or {}).get("byDefault"):
            ans = rv["answer"]   # an untouched pre-tick (a fresh browser) never replaces the director's earlier answer
        review = {"verdict": e.get("verdict"), "answer": ans, "note": (e.get("note") or "").strip(),
                  "camera": "director" if changed else rv.get("camera", "blockout"), "export": name,
                  "exported": exp.get("exported"), "markedAt": e.get("at"), "applied": today}
        other_camera = bool(ans and ans.get("id") in index and ans["id"] != sid)
        if e.get("verdict") == "right" and not other_camera:
            review["cameraApproved"] = sh["camera"]
        elif (e.get("verdict") is None and not changed and not other_camera and rv.get("cameraApproved")
              and cam_same(rv["cameraApproved"], sh["camera"])):   # never carry an approval to another view
            review["cameraApproved"] = rv["cameraApproved"]   # a note alone keeps an earlier approval
            if rv.get("verdict") == "right":
                review["verdict"] = "right"                       # approved() needs the verdict too
        sh["review"] = review
        if not hist:
            sh.pop("history", None)
        src.dirty = True
        if other_camera:
            decide.append((sid, src.location, ans))
        applied.append((sid, src.location, dict(e, verdict=review["verdict"], answer=ans), changed))   # as written

    # summary
    lines = [f"# {name} location review", "",
             f"{len(applied)} applied, {len(refused)} refused, {len(skipped)} skipped (already applied or untouched), "
             f"{len(decide)} need a decision and {len(rerender)} cameras changed."
             f"{' Dry run only. Nothing written.' if a.dry_run else ''}", "",
             f"<!-- generated by film-blockout scripts/apply_review.py from {kept.name}, do not edit -->", "",
             f"Export `{kept.name}` ({len(exp['shots'])} entries, exported {exp.get('exported')}, "
             f"page built {exp.get('built')}). Reviewed {today}.", ""]
    if applied:
        lines += ["## Applied", "", "| Shot | Location | Verdict | Camera | Answer | Note |", "|---|---|---|---|---|---|"]
        for sid, loc, e, changed in applied:
            ans = (e.get("answer") or {}).get("label", "")
            note = (e.get("note") or "").replace("|", "/").replace("\n", " ")
            lines.append(f"| {sid} | {loc} | {e.get('verdict') or 'none'} | {'director: ' + fmt_cam(e['camera']) if changed else 'kept'} | {ans} | {note} |")
        lines.append("")
    if refused:
        lines += ["## Refused (nothing written for these shots)", ""]
        lines += [f"- {sid}: {why}." for sid, e, why in refused]
        lines += ["", "Rebuild the page (build_page.py) and ask the director to look at these shots again.", ""]
    if decide:
        lines += ["## Needs a decision (answer names another camera)", ""]
        lines += [f"- {sid} ({loc}): \"{ans.get('label')}\" (id {ans.get('id')}). Apply by hand: copy that camera, retire "
                  f"one of the two, or record why both stay. Rebuild and confirm the chosen angle with the director." for sid, loc, ans in decide]
        lines.append("")
    if skipped:
        lines += ["## Skipped", ""] + [f"- {sid} ({loc}): {why}" for sid, loc, why in skipped] + [""]
    lines += ["## For DECISIONS.md", "",
              "Complete the question, verbatim answer and superseded decision for each resolved shot.", "",
              f"| {today} | Blockout cameras (the camera half of the sheets checkpoint) | `{kept.name}` | <question> | <director's exact words> | <earlier decision or none> |", ""]
    summary = "\n".join(lines)
    print(summary)
    if a.dry_run:
        return 1 if refused else 0

    if skipped and not applied and not refused:
        return 0  # keep the original summary on an unchanged replay
    for src in sources:
        if src.dirty:
            write_json(src.path, src.doc, src.indent)
    reviews.mkdir(parents=True, exist_ok=True)
    if not in_reviews:
        if not kept.exists():
            tmp = kept.with_name(kept.name + ".tmp")
            tmp.write_bytes(exp_path.read_bytes())
            os.replace(tmp, kept)
    out = reviews / f"{name}-applied.md"
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(summary + "\n", encoding="utf-8")
    os.replace(tmp, out)
    print(f"wrote {out}")

    failed = 0
    if not a.no_render:
        for loc, sid in rerender:
            cmd = [c.format(location=loc, shot=sid) for c in render_cmd]
            r = subprocess.run(cmd, cwd=cwd)
            failed += r.returncode != 0
    if not a.no_page and not page_cmd and not a.scenes and (applied or rerender):
        print("no film project: rebuild the page with build_page.py --blockouts DIR --out FILE.html")
    if not a.no_page and page_cmd and (applied or rerender):
        r = subprocess.run(page_cmd, cwd=cwd)
        failed += r.returncode != 0
    if failed:
        return 3
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
