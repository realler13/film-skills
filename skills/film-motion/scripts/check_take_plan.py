#!/usr/bin/env python3
"""Check each take in 06-production/shot-inputs.json. Write nothing.

Use project.json paths.shotInputs or --file for an older layout. Read a JSON list of rows
or {"shots": [...]}. Check inputs, prompt, start hash, length, retries and ceilings.
Totals include every row. Filters only narrow the shortlist for the card builders.
See references/take-plan.md for the approval steps. Exit 1 on failed checks, 2 on bad input.

Routing (director, 13 Dec 2026, after Omni beat LTX-2.5 and Wan 2.2 on all four silent shots: "only lipsync on
LTX for close ups"): silent picture is Flow Omni; a lip-sync close-up is approach ltx-lipsync on supplier
ltx-runpod (inputs.still, inputs.endStill from the same locked camera, inputs.stem, lockedCamera true, the
background motion in the prompt, pod.hardStopMinutes); Seedance only when credits allow (a warning asks).
"""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

PAID = {"flow", "seedance", "ltx-runpod"}
APPROACHES = {
    # approach: supplier it belongs to
    "start-frame": "flow",
    "start-end": "flow",
    "continue": "flow",
    "elements": "flow",
    "seedance-reference": "seedance",
    "seedance-elements": "seedance",
    "seedance-start-end": "seedance",
    "ltx-lipsync": "ltx-runpod",
    "code": "code",
    "still-code-move": "code",
    "local-edit": "local",
    "reuse": "reuse",
}
UNTESTED = {"seedance-elements", "seedance-start-end"}
# Omni Flash 1.2, checked 12 Dec 2026. See film-flow/references/flow-facts.md.
FLOW_MIN_SECONDS, FLOW_BASE_SECONDS, FLOW_MAX_SECONDS = 3, 10, 15
GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}
# Older or other skills' names for the same fields (film-flow's make_flow_cards.py, Nov 2026). They are read,
# with a warning, so a plan written with them is still checked; the names above are the schema.
APPROACH_ALIASES = {"start-only": "start-frame", "local": "local-edit"}
FIELD_ALIASES = {"seconds": "secondsPerOutput", "handle": "handleSeconds"}



def disposed(row):
    """A row, still or take marked failed, rejected, superseded, retired, replaced, or with a FAIL/REDO/FIX/DROP
    status or verdict (the same test as film-books pagekit.failed)."""
    if not isinstance(row, dict):
        return False
    if any(row.get(k) for k in ("failed", "rejected", "superseded", "retired", "replacedBy")):
        return True
    for key in ("status", "state", "verdict", "pictureStatus", "stillVerdict"):
        v = row.get(key)
        if isinstance(v, dict):
            if disposed(v):
                return True
        elif re.match(r"^(?:fail(?:ed)?|reject(?:ed)?|redo|fix|drop(?:ped)?|discard(?:ed)?|superseded|retired)\b",
                      str(v or "").strip(), re.I):
            return True
    return False


def still_verdict(row, take):
    """The start image's verdict: every stillVerdict given (on the shot and on its take) must agree, so a GO on the
    row cannot hide a REDO on the take. Returns the first one that is not GO, else the first given, else ''."""
    vs = [str(v).upper() for v in (row.get("stillVerdict"), (take or {}).get("stillVerdict")) if v]
    return next((v for v in vs if v not in GOOD_VERDICTS), vs[0] if vs else "")

def normalise(take, sid, warns):
    """Return a copy of the take object in the schema's names, warning on each alias used."""
    take = dict(take)
    used = []
    ap = take.get("approach")
    if ap in APPROACH_ALIASES:
        take["approach"] = APPROACH_ALIASES[ap]
        used.append(f"approach {ap} -> {take['approach']}")
    if "supplier" not in take and take.get("approach") in APPROACHES:
        take["supplier"] = APPROACHES[take["approach"]]
    elif take.get("supplier") == "flow" and take.get("approach") in ("local-edit", "code", "reuse"):
        take["supplier"] = APPROACHES[take["approach"]]
        used.append(f"supplier flow -> {take['supplier']} for approach {take['approach']}")
    for old, new in FIELD_ALIASES.items():
        if old in take and new not in take:
            take[new] = take.pop(old)
            used.append(f"{old} -> {new}")
    inputs = take.get("inputs")
    if isinstance(inputs, list):
        inputs = {"references": inputs}
        used.append("inputs list -> inputs.references")
    inputs = dict(inputs or {})
    for old, new in (("still", "still"), ("first", "still"), ("last", "endStill")):
        if take.get(old) and not inputs.get(new):
            inputs[new] = take[old]
            used.append(f"{old} -> inputs.{new}")
    take["inputs"] = inputs
    if isinstance(take.get("rate"), (int, float)):
        take["rate"] = {"amount": take["rate"], "per": "second", "unit": "credits"}
        used.append("rate number -> rate.amount per second")
    if "ratePerOutput" in take and not isinstance(take.get("rate"), dict):
        take["rate"] = {"amount": take.pop("ratePerOutput"), "per": "output", "unit": "credits"}
        used.append("ratePerOutput -> rate.amount per output")
    if "tries" in take and "outputs" not in take:
        tries = float(take.pop("tries"))
        take["outputs"], take["retries"] = (1, tries - 1) if tries else (0, 0)
        used.append("tries -> outputs + retries")
    if used:
        warns.append(f"{sid}: read with other names ({'; '.join(used)}); the schema is film-motion's take-plan.md")
    return take


def load_rows(path):
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    if isinstance(data, dict):
        data = data.get("shots", data.get("rows"))
    if not isinstance(data, list):
        print(f"{path}: expected a list of rows or {{\"shots\": [...]}}", file=sys.stderr)
        sys.exit(2)
    return data


DEFAULT_SHOT_INPUTS = "06-production/shot-inputs.json"  # film-project templates/layout.json, paths.shotInputs


def default_file(given_project):
    """The take plan's path when --file is not given: project.json paths.shotInputs, else the standard's."""
    project_path = Path(given_project) if given_project else None
    if project_path is None:
        for parent in [Path.cwd(), *Path.cwd().parents]:
            if (parent / "project.json").is_file():
                project_path = parent / "project.json"
                break
    if project_path is None or not project_path.is_file():
        return Path(DEFAULT_SHOT_INPUTS)
    try:
        paths = json.loads(project_path.read_text()).get("paths") or {}
    except (OSError, json.JSONDecodeError):
        paths = {}
    rel = paths.get("shotInputs") if isinstance(paths, dict) else None
    return project_path.parent / (rel or DEFAULT_SHOT_INPUTS)


def has_take(folder, sid):
    """A take on disk anywhere under folder: <ID>-tNN.* (the ingest tool's links) or <ID>-take*."""
    root = Path(folder)
    return any(root.rglob(f"{sid}-t[0-9][0-9]*")) or any(root.rglob(f"*{sid}-take*"))


def find_project(path, given):
    if given:
        return Path(given)
    for parent in [path.parent, *path.parents]:
        if (parent / "project.json").is_file():
            return parent / "project.json"
    return None


def parse_budget(text):
    """'1206' -> {'*': 1206}; 'flow=900,seedance=40' -> per supplier."""
    out = {}
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            key, val = part.split("=", 1)
            out[key.strip()] = float(val)
        else:
            out["*"] = float(part)
    return out


def budget_from_project(project):
    """Accepts budget: N | {supplier: N} | {supplier: {cap: N}} | {total: N, ...}."""
    raw = project.get("budget")
    if raw is None:
        return {}
    if isinstance(raw, (int, float)):
        return {"*": float(raw)}
    out = {}
    for key, val in raw.items():
        if key.startswith("_"):
            continue
        if isinstance(val, dict):
            val = val.get("cap", val.get("credits", val.get("max")))
        if isinstance(val, (int, float)):
            out["*" if key == "total" else key] = float(val)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", help="rows with take objects (default: project.json paths.shotInputs, else "
                                   "06-production/shot-inputs.json, under the film root found from here)")
    ap.add_argument("--root", help="folder that paths in the rows are relative to (default: the project root, "
                                   "the folder holding project.json, else the file's folder)")
    ap.add_argument("--project", help="project.json to read fps and budget from")
    ap.add_argument("--budget", help="caps: a total ('1206') or per supplier ('flow=900,seedance=40'); "
                                     "overrides project.json")
    ap.add_argument("--fps", type=float, help="frames per second for start/end (default: project.json fps, else 30)")
    ap.add_argument("--words", help="apply lo,hi to all Flow prompts (default 60,140 for frames and 60,470 for ingredients)")
    ap.add_argument("--skip-files", action="store_true",
                    help="do not look at the disk (still, prompt, hashes): shape and sums only")
    ap.add_argument("--cashback", nargs="+", default=[], metavar="ID", help="ids confirmed to use cashback only")
    ap.add_argument("--batch", type=int, help="list only this batch in the shortlist")
    ap.add_argument("--takes", help="takes folder, usually 09-takes; rows with a file <ID>-tNN.* or <ID>-take* "
                                    "anywhere under it leave the shortlist")
    args = ap.parse_args()

    path = Path(args.file) if args.file else default_file(args.project)
    rows = load_rows(path)
    project_path = find_project(path.resolve(), args.project)
    project = {}
    if project_path and project_path.is_file():
        try:
            project = json.loads(project_path.read_text())
        except json.JSONDecodeError as exc:
            print(f"{project_path}: {exc}", file=sys.stderr)
            sys.exit(2)
    if args.root:
        root = Path(args.root)
    elif project_path and project_path.is_file():
        root = project_path.parent
    else:
        root = path.resolve().parent
    fps = args.fps if args.fps is not None else float(project.get("fps", 30))
    caps = parse_budget(args.budget) if args.budget else budget_from_project(project)
    try:
        lo, hi = (int(x) for x in (args.words or "60,140").split(","))
        if not 0 < lo <= hi:
            raise ValueError
    except ValueError:
        ap.error("--words needs a positive minimum and maximum, e.g. 60,140")
    if not math.isfinite(fps) or fps <= 0 or any(not math.isfinite(v) or v < 0 for v in caps.values()):
        ap.error("use a positive fps and finite, nonnegative caps")

    fails, warns = [], []
    sums = {}  # supplier -> dict
    units = {}
    now = []
    seen = set()

    if not rows:
        fails.append("empty plan")
    for row in rows:
        if not isinstance(row, dict) or not str(row.get("id") or "").strip():
            fails.append("row without a shot id")
            continue
        sid = str(row["id"])
        if sid in seen:
            fails.append(f"{sid}: id appears twice")
        seen.add(sid)
        take = row.get("take")
        if not isinstance(take, dict):
            fails.append(f"{sid}: missing or invalid take object")
            continue
        try:
            take = normalise(take, sid, warns)
        except (ValueError, TypeError):
            fails.append(f"{sid}: invalid inputs or tries")
            continue
        fails_before = len(fails)
        supplier = take.get("supplier")
        approach = take.get("approach")
        if approach not in APPROACHES:
            fails.append(f"{sid}: unknown approach {approach!r} (one of {', '.join(sorted(APPROACHES))})")
            continue
        if supplier != APPROACHES[approach]:
            fails.append(f"{sid}: approach {approach} belongs to supplier {APPROACHES[approach]}, not {supplier!r}")
            continue
        if approach in UNTESTED:
            warns.append(f"{sid}: {approach} is untested (Nov 2026): try it on one clip and record the result")

        rate = take.get("rate") or {}
        if not isinstance(rate, dict):
            fails.append(f"{sid}: invalid rate")
            continue
        try:
            outputs = float(take.get("outputs", 0))
            retries = float(take.get("retries", 0))
            secs = float(take.get("secondsPerOutput", 0))
            amount = float(rate.get("amount", 0))
            ceiling = float(take.get("ceiling", 0))
            default_edit = (row["end"] - row["start"]) / fps if "start" in row and "end" in row else 0
            edit = float(take.get("editSeconds", default_edit))
            handle = float(take.get("handleSeconds", 0))
            if (not outputs.is_integer() or not retries.is_integer() or
                    any(not math.isfinite(n) or n < 0 for n in (outputs, retries, secs, amount, ceiling, edit, handle))):
                raise ValueError
            outputs, retries = int(outputs), int(retries)
        except (ValueError, TypeError, OverflowError):
            fails.append(f"{sid}: use whole counts and finite, nonnegative lengths, rates and ceilings")
            continue
        per = rate.get("per", "second")
        unit = rate.get("unit", "credits")
        if per not in ("second", "output") or not isinstance(unit, str) or not unit.strip():
            fails.append(f"{sid}: rate needs per second or output and a unit")
            continue

        def cost(n_out):
            return n_out * (secs * amount if per == "second" else amount)

        first, full = cost(outputs), cost(outputs + retries)

        if supplier in PAID:
            model = str(take.get("model") or "").strip()
            if not model or "<" in model:
                warns.append(f"{sid}: fill in the model from the picker before making cards")
                model = ""
            if supplier == "flow":
                if re.search(r"\bveo\b", model, re.I):
                    fails.append(f"{sid}: retired studio model. Check the Omni picker and re-quote")
                if unit != "credits":
                    fails.append(f"{sid}: quote Flow in credits")
                multiple = take.get("perGeneration", 1)
                if isinstance(multiple, bool) or not isinstance(multiple, int) or multiple <= 0 or outputs % multiple \
                        or retries % multiple:
                    fails.append(f"{sid}: perGeneration must be a whole number that divides the outputs and the retries")
            if outputs < 1:
                fails.append(f"{sid}: a {supplier} row needs at least one output")
            if secs <= 0:
                fails.append(f"{sid}: secondsPerOutput missing")
            if not rate:
                fails.append(f"{sid}: no rate (amount, per second or per output, unit, date read)")
            elif amount <= 0:
                warns.append(f"{sid}: rate amount not filled: read the price on the day before C7")
            elif not str(rate.get("read") or "").strip():
                warns.append(f"{sid}: rate has no 'read' date: read it from the picker on the day")
            if edit <= 0:
                fails.append(f"{sid}: no positive edit length")
            if "ceiling" not in take:
                fails.append(f"{sid}: no ceiling")
            elif full > ceiling + 1e-9:
                fails.append(f"{sid}: {full:g} {unit} at full retries exceeds its ceiling {ceiling}")
            if secs and edit + handle > secs + 1e-9:
                fails.append(f"{sid}: edit {edit:.3f} s + handle {handle:.3f} s is longer than the "
                             f"{secs:g} s generated")
            if supplier == "flow" and secs:
                if not FLOW_MIN_SECONDS <= secs <= FLOW_MAX_SECONDS:
                    warns.append(f"{sid}: {secs:g} s outside Omni's {FLOW_MIN_SECONDS} to "
                                 f"{FLOW_MAX_SECONDS} s range. Check the picker")
                if secs > FLOW_BASE_SECONDS:
                    warns.append(f"{sid}: verify subscriber access for {secs:g} s in the picker")
                    if per != "output":
                        fails.append(f"{sid}: set rate.per to output and quote the whole clip. "
                                     f"The rate rises after {FLOW_BASE_SECONDS} s")
            if supplier == "seedance" and secs and (secs != int(secs) or not 4 <= secs <= 15):
                warns.append(f"{sid}: The Nov 2026 Seedance kit used whole seconds from 4 to 15. Check {secs:g} s on this route")
            inputs = take.get("inputs") or {}
            refs = inputs.get("references") or []
            if not isinstance(refs, list) or any(not isinstance(r, str) or not r.strip() for r in refs):
                fails.append(f"{sid}: inputs.references must be a list of paths")
                continue
            ingredients = approach in ("elements", "seedance-elements")
            still = inputs.get("still") or row.get("still")
            if isinstance(still, dict):
                still = still.get("file")
            paths = [still, inputs.get("endStill"), inputs.get("stem"), take.get("promptFile")]
            if any(p and not isinstance(p, str) for p in paths):
                fails.append(f"{sid}: supply file paths as strings")
                continue
            if ingredients:
                if not refs:
                    fails.append(f"{sid}: {approach} needs inputs.references")
                if approach == "elements" and (still or inputs.get("endStill") or take.get("stillSha256")
                                               or row.get("stillPlanned") is True):
                    fails.append(f"{sid}: {approach} uses references without a start or end frame")
                if approach == "elements" and row.get("stillPlanned") is not False:
                    warns.append(f"{sid}: set stillPlanned: false on an ingredients shot (G6 asks for a first frame otherwise)")
            else:
                if not still:
                    fails.append(f"{sid}: no still")
                if supplier == "flow" and refs:
                    fails.append(f"{sid}: Flow frame rows cannot also attach ingredients")
            if supplier == "flow" and take.get("resolution", "720p") != "720p":
                fails.append(f"{sid}: plan Flow at 720p")
            if supplier == "seedance":
                resolution = take.get("resolution", "720p")
                if resolution not in ("720p", "1080p"):
                    fails.append(f"{sid}: unexpected Seedance resolution {resolution}")
                if resolution == "1080p" and sid not in args.cashback:
                    fails.append(f"{sid}: 1080p needs verified cashback funding (--cashback ID)")
                if outputs > 1:   # build_web_pack.py --plan refuses it too
                    fails.append(f"{sid}: Seedance runs one take per job: outputs 1, plan a second job for a second take")
            prompt_file = take.get("promptFile")
            if not prompt_file:
                fails.append(f"{sid}: no prompt file")
            if approach in ("start-end", "seedance-start-end") and not inputs.get("endStill"):
                fails.append(f"{sid}: {approach} needs inputs.endStill")
            if approach == "seedance-reference" and not inputs.get("stem") and not take.get("silent"):
                warns.append(f"{sid}: Seedance reference row without a stem window (set silent: true if meant)")
            if approach == "seedance-reference" and len(refs) > 1:
                fails.append(f"{sid}: seedance-reference takes one reference sheet; more is the untested elements trial")
            if approach == "seedance-reference" and inputs.get("stem") and not refs:
                fails.append(f"{sid}: a vocal window needs its reference sheet in inputs.references")
            if supplier == "ltx-runpod":
                if not inputs.get("endStill"):
                    fails.append(f"{sid}: ltx-lipsync needs inputs.endStill from the same locked camera")
                if not inputs.get("stem"):
                    fails.append(f"{sid}: ltx-lipsync needs inputs.stem, the gated vocal window")
                if take.get("lockedCamera") is not True:
                    fails.append(f"{sid}: ltx-lipsync is a locked camera: set lockedCamera: true and move only the background")
                pod = take.get("pod") if isinstance(take.get("pod"), dict) else {}
                stop = pod.get("hardStopMinutes")
                if isinstance(stop, bool) or not isinstance(stop, (int, float)) or not 0 < stop <= 240:
                    fails.append(f"{sid}: the RunPod pod needs a hard stop: pod.hardStopMinutes (1 to 240)")
                if row.get("closeUp") is False:
                    fails.append(f"{sid}: LTX is only for lip-sync close-ups (director, 13 Dec 2026); a wider or silent shot goes to Flow Omni")
                pf = root / prompt_file if prompt_file else None
                if pf and pf.is_file() and not re.search(r"\bbackground\b", pf.read_text(encoding="utf-8", errors="replace"), re.I):
                    warns.append(f"{sid}: say what moves in the background in the LTX prompt (the camera stays locked)")
            if supplier == "seedance":
                warns.append(f"{sid}: Seedance only when credits allow (director, 13 Dec 2026): a lip-sync close-up goes to "
                             f"ltx-runpod, silent picture to Flow Omni; keep this row only with budget.seedance approved")
                if take.get("silent"):
                    warns.append(f"{sid}: a silent Seedance row: silent picture goes to Flow Omni unless the director chose otherwise")
            if approach == "continue" and not inputs.get("fromTake"):
                fails.append(f"{sid}: continue needs inputs.fromTake (the earlier take and its frame)")
            if not args.skip_files:
                if still and not (root / still).is_file():
                    fails.append(f"{sid}: still not on disk: {still}")
                elif still:
                    want = str(take.get("stillSha256") or "").lower().removeprefix("sha256:")
                    if not want:
                        fails.append(f"{sid}: no stillSha256 recorded: the prompt cannot be checked for staleness")
                    elif sha256(root / still) != want:
                        fails.append(f"{sid}: STALE: the still changed after the prompt was written; "
                                     "look at the new still and rewrite the prompt")
                for key in ("endStill", "stem"):
                    if inputs.get(key) and not (root / inputs[key]).is_file():
                        fails.append(f"{sid}: {key} not on disk: {inputs[key]}")
                for ref in refs:
                    if not (root / ref).is_file():
                        fails.append(f"{sid}: reference not on disk: {ref}")
                if prompt_file:
                    pf = root / prompt_file
                    if not pf.is_file():
                        fails.append(f"{sid}: prompt file not on disk: {prompt_file}")
                    else:
                        n = len(pf.read_text().split())
                        # Match film-flow's house prompt checks. --words overrides both routes.
                        limit = 470 if ingredients and not args.words else hi
                        if not n:
                            fails.append(f"{sid}: empty prompt")
                        elif supplier == "flow" and not lo <= n <= limit:
                            fails.append(f"{sid}: Flow prompt is {n} words ({lo} to {limit})")
        else:
            if first or full:
                fails.append(f"{sid}: a {supplier} row carries {full:g} {unit}; it should cost nothing")
            if outputs or retries:
                fails.append(f"{sid}: a {supplier} row must plan zero outputs and retries")
            if supplier == "code":
                render = take.get("render") or {}
                missing = [k for k in ("engine", "frames", "machine") if not render.get(k)]
                if missing:
                    fails.append(f"{sid}: code row needs render.{', render.'.join(missing)}")
            if supplier == "reuse" and not (take.get("reuse") or {}).get("from"):
                fails.append(f"{sid}: reuse row needs reuse.from (the shot or take reused)")
        if not take.get("post"):
            warns.append(f"{sid}: no 'post' line (what code adds after the take, or 'Use the captured action.')")

        s = sums.setdefault(supplier, {"rows": 0, "out1": 0, "outN": 0, "sec1": 0.0, "secN": 0.0,
                                       "cost1": 0.0, "costN": 0.0})
        s["rows"] += 1
        if supplier in PAID:
            units.setdefault(supplier, set()).add(unit)
            s["out1"] += outputs
            s["outN"] += outputs + retries
            s["sec1"] += outputs * secs
            s["secN"] += (outputs + retries) * secs
            s["cost1"] += first
            s["costN"] += full
            verdict = still_verdict(row, take)
            held = (disposed(row) or disposed(row.get("still")) or disposed(take)
                    or any(d.get(k) for d in (row, take) for k in ("wait", "stale", "problems")))
            reviewed = not held and ((ingredients and not verdict) or verdict in GOOD_VERDICTS)
            if held:
                warns.append(f"{sid}: held (failed, replaced, FIX/REDO or waiting), so it is not in the run-now list")
            elif not reviewed and not ingredients:
                warns.append(f"{sid}: no stillVerdict GO on the start image yet, so it is not in the run-now list")
            clean = len(fails) == fails_before and approach not in UNTESTED and not args.skip_files
            priced = amount > 0 and ceiling > 0 and str(rate.get("read") or "").strip() and (supplier in caps or "*" in caps)
            if (clean and reviewed and priced and model and (args.batch is None or take.get("batch") == args.batch)
                    and not (args.takes and has_take(args.takes, sid))):
                b = take.get("batch")
                now.append((b if isinstance(b, int) and not isinstance(b, bool) else 0, sid, supplier, approach, outputs, secs, first, unit))

    # budget
    for supplier, s in sums.items():
        if len(units.get(supplier, ())) > 1:
            fails.append(f"{supplier}: rows mix units {sorted(units[supplier])}; give one unit per supplier")
        cap = caps.get(supplier)
        if cap is not None and s["costN"] > cap + 1e-9:
            fails.append(f"{supplier}: {s['costN']:g} at full retries exceeds the cap {cap:g}")
    if "*" in caps:
        all_units = set().union(*units.values()) if units else set()
        total = sum(s["costN"] for s in sums.values())
        if len(all_units) > 1:
            fails.append(f"a total budget cannot add {sorted(all_units)}; give caps per supplier")
        elif total > caps["*"] + 1e-9:
            fails.append(f"total {total:g} at full retries exceeds the budget {caps['*']:g}")
    for supplier in sorted(PAID.intersection(sums)):
        if supplier not in caps and "*" not in caps:
            warns.append(f"{supplier}: no budget given (--budget or project.json budget). Totals are unchecked")

    print(f"Take plan: {path}  ({sum(s['rows'] for s in sums.values())} rows with a take object, fps {fps:g})")
    print(f"{'supplier':10} {'rows':>4} {'outputs':>8} {'seconds':>8} {'cost':>9}   "
          f"{'+retries':>8} {'seconds':>8} {'cost':>9}  cap")
    for supplier, s in sorted(sums.items()):
        unit = "/".join(sorted(units.get(supplier, {"-"})))
        cap = caps.get(supplier)
        print(f"{supplier:10} {s['rows']:>4} {s['out1']:>8} {s['sec1']:>8g} {s['cost1']:>9g}   "
              f"{s['outN']:>8} {s['secN']:>8g} {s['costN']:>9g}  {'' if cap is None else f'{cap:g} '}{unit}")
    if "*" in caps:
        print(f"total budget {caps['*']:g}")

    if fails:
        now.clear()
    print(f"\nCard candidates ({len(now)}). Verify references, approvals and the current quote before any job.")
    for batch, sid, supplier, approach, outputs, secs, first, unit in sorted(now, key=lambda r: (r[0], r[1])):
        print(f"  batch {batch}  {sid:8} {supplier:9} {approach:20} {outputs} x {secs:g} s  {first:g} {unit}")
    if now and args.batch is None and len({r[0] for r in now}) > 1:
        print("  Review the first five approved shots before the rest.")

    for w in warns:
        print(f"WARN {w}")
    for f in fails:
        print(f"FAIL {f}")
    print("PASS" if not fails else f"{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
