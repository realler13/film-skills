#!/usr/bin/env python3
"""Check a film's take plan and print its budget and its generate-now list.

The take plan is the `take` object inside each row of 06-production/shot-inputs.json (one row per shot; the
film-project skill owns the rows, film-motion owns the `take` object). Without --file the script finds that
file through the film's project.json: its `paths` map, key `shotInputs`, else the folder standard's default
06-production/shot-inputs.json (film-project, references/layout.md), so an older film that maps its own
folders there is read too. It also reads any JSON file given with --file (a list of rows, or
{"shots": [...]}), and writes nothing.

For every row with a `take` object it checks:
  - the approach is known and its supplier matches;
  - paid rows (flow, seedance): a still and a prompt file exist on disk, the still's SHA-256 matches the one
    recorded when the prompt was written (else the prompt is stale), a ceiling is set and the planned cost at
    full retries does not exceed it, the generated length is at least the edit length plus the handle;
  - Flow rows: the prompt is 60 to 140 words (--words to change), the length is 4, 6 or 8 s (a warning);
  - Seedance rows: whole seconds from 4 to 15 (a warning);
  - code rows: a render line (engine, frames, machine) and zero credits;
  - local-edit and reuse rows: zero outputs; a reuse row names what it reuses.
Then it sums outputs, generated seconds and cost per supplier (first pass, and with all planned retries) and
fails when a supplier's total exceeds its cap, or the whole plan exceeds the total budget. Caps come from
--budget, else from the `budget` key of project.json (the nearest one above the file, or given with
--project).

Exit 0 when everything passes, 1 on any failure, 2 on bad input.

Examples:
  python3 check_take_plan.py                                   # from the film's root: 06-production/shot-inputs.json
  python3 check_take_plan.py --file 06-production/shot-inputs.json --budget flow=1206
  python3 check_take_plan.py --file take-plan.json --skip-files   # shape and sums only (templates)
  python3 check_take_plan.py --batch 1 --takes 09-takes          # generate-now for batch 1, minus rows with takes
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

PAID = {"flow", "seedance"}
APPROACHES = {
    # approach: supplier it belongs to
    "start-frame": "flow",
    "start-end": "flow",
    "continue": "flow",
    "elements": "flow",
    "seedance-reference": "seedance",
    "seedance-elements": "seedance",
    "seedance-start-end": "seedance",
    "code": "code",
    "still-code-move": "code",
    "local-edit": "local",
    "reuse": "reuse",
}
UNTESTED = {"elements", "seedance-elements", "seedance-start-end"}
FLOW_SECONDS = {4, 6, 8}
GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}
# Older or other skills' names for the same fields (film-flow's make_flow_cards.py, Nov 2026). They are read,
# with a warning, so a plan written with them is still checked; the names above are the schema.
APPROACH_ALIASES = {"start-only": "start-frame", "local": "local-edit"}
FIELD_ALIASES = {"seconds": "secondsPerOutput", "handle": "handleSeconds"}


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
        tries = int(take.pop("tries"))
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
    ap.add_argument("--words", default="60,140", help="Flow prompt word range (default 60,140)")
    ap.add_argument("--skip-files", action="store_true",
                    help="do not look at the disk (still, prompt, hashes): shape and sums only")
    ap.add_argument("--batch", type=int, help="list only this batch in the generate-now list")
    ap.add_argument("--takes", help="takes folder, usually 09-takes; rows with a file <ID>-tNN.* or <ID>-take* "
                                    "anywhere under it leave the generate-now list")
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
    fps = args.fps or float(project.get("fps", 30))
    caps = parse_budget(args.budget) if args.budget else budget_from_project(project)
    lo, hi = (int(x) for x in args.words.split(","))

    fails, warns = [], []
    sums = {}  # supplier -> dict
    units = {}
    now = []
    seen = set()

    for row in rows:
        sid = row.get("id", "?")
        if sid in seen:
            fails.append(f"{sid}: id appears twice")
        seen.add(sid)
        take = row.get("take")
        if take is None:
            continue
        if not isinstance(take, dict):
            fails.append(f"{sid}: take is not an object")
            continue
        take = normalise(take, sid, warns)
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

        outputs = int(take.get("outputs", 0))
        retries = int(take.get("retries", 0))
        secs = float(take.get("secondsPerOutput", 0))
        rate = take.get("rate") or {}
        amount = float(rate.get("amount", 0))
        per = rate.get("per", "second")
        unit = rate.get("unit", "credits")
        if "start" in row and "end" in row:
            edit = (row["end"] - row["start"]) / fps
        else:
            edit = None
        edit = float(take.get("editSeconds", edit if edit is not None else 0))
        handle = float(take.get("handleSeconds", 0))

        def cost(n_out):
            return n_out * (secs * amount if per == "second" else amount)

        first, full = cost(outputs), cost(outputs + retries)

        if supplier in PAID:
            if outputs < 1:
                fails.append(f"{sid}: a {supplier} row needs at least one output")
            if secs <= 0:
                fails.append(f"{sid}: secondsPerOutput missing")
            if not rate:
                fails.append(f"{sid}: no rate (amount, per second or per output, unit, date read)")
            elif amount <= 0:
                warns.append(f"{sid}: rate amount not filled: read the price on the day before C7")
            elif not rate.get("read"):
                warns.append(f"{sid}: rate has no 'read' date: read it from the picker on the day")
            ceiling = take.get("ceiling")
            if ceiling is None:
                fails.append(f"{sid}: no ceiling")
            elif full > float(ceiling) + 1e-9:
                fails.append(f"{sid}: {full:g} {unit} at full retries exceeds its ceiling {ceiling}")
            if secs and edit + handle > secs + 1e-9:
                fails.append(f"{sid}: edit {edit:.3f} s + handle {handle:.3f} s is longer than the "
                             f"{secs:g} s generated")
            if supplier == "flow" and secs and secs not in FLOW_SECONDS:
                warns.append(f"{sid}: Flow offered 4, 6 or 8 s in Nov 2026, not {secs:g} s (check the picker)")
            if supplier == "seedance" and secs and (secs != int(secs) or not 4 <= secs <= 15):
                warns.append(f"{sid}: Seedance takes whole seconds from 4 to 15 (Nov 2026), not {secs:g}")
            inputs = take.get("inputs") or {}
            still = inputs.get("still") or row.get("still")
            prompt_file = take.get("promptFile")
            if not still:
                fails.append(f"{sid}: no still")
            if not prompt_file:
                fails.append(f"{sid}: no prompt file")
            if approach in ("start-end", "seedance-start-end") and not inputs.get("endStill"):
                fails.append(f"{sid}: {approach} needs inputs.endStill")
            if approach == "seedance-reference" and not inputs.get("stem") and not take.get("silent"):
                warns.append(f"{sid}: Seedance reference row without a stem window (set silent: true if meant)")
            if approach == "continue" and not inputs.get("fromTake"):
                fails.append(f"{sid}: continue needs inputs.fromTake (the earlier take and its frame)")
            if not args.skip_files:
                if still and not (root / still).is_file():
                    fails.append(f"{sid}: still not on disk: {still}")
                elif still:
                    want = take.get("stillSha256")
                    if not want:
                        warns.append(f"{sid}: no stillSha256 recorded: the prompt cannot be checked for staleness")
                    elif sha256(root / still) != want:
                        fails.append(f"{sid}: STALE: the still changed after the prompt was written; "
                                     "look at the new still and rewrite the prompt")
                for key in ("endStill", "stem"):
                    if inputs.get(key) and not (root / inputs[key]).is_file():
                        fails.append(f"{sid}: {key} not on disk: {inputs[key]}")
                for ref in inputs.get("references", []):
                    if not (root / ref).is_file():
                        fails.append(f"{sid}: reference not on disk: {ref}")
                if prompt_file:
                    pf = root / prompt_file
                    if not pf.is_file():
                        fails.append(f"{sid}: prompt file not on disk: {prompt_file}")
                    elif supplier == "flow":
                        n = len(pf.read_text().split())
                        if not lo <= n <= hi:
                            fails.append(f"{sid}: Flow prompt is {n} words ({lo} to {hi})")
        else:
            if first or full:
                fails.append(f"{sid}: a {supplier} row carries {full:g} {unit}; it should cost nothing")
            if supplier in ("local", "reuse") and outputs:
                fails.append(f"{sid}: a {supplier} row plans {outputs} outputs; it should plan none")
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
            verdict = str(row.get("stillVerdict", take.get("stillVerdict", "GO"))).upper()
            took = False
            if args.takes:
                took = has_take(args.takes, sid)
            clean = len(fails) == fails_before
            priced = amount > 0 and take.get("ceiling") not in (None, 0)
            if clean and priced and verdict in GOOD_VERDICTS and not took and (args.batch is None or take.get("batch") == args.batch):
                now.append((take.get("batch", 0), sid, supplier, approach, outputs, secs, first, unit))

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
    if not caps and any(sup in PAID for sup in sums):
        warns.append("no budget given (--budget or project.json budget): sums printed, not checked")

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

    print(f"\nGenerate now ({len(now)} rows that pass, are priced, have a good still verdict and no take yet; printed only: "
          "film-flow and film-seedance write generate-now.json)")
    for batch, sid, supplier, approach, outputs, secs, first, unit in sorted(now, key=lambda r: (r[0], r[1])):
        print(f"  batch {batch}  {sid:8} {supplier:9} {approach:20} {outputs} x {secs:g} s  {first:g} {unit}")
    if now and args.batch is None and len({r[0] for r in now}) > 1:
        print("  Run batch 1 (the first five) and look at it before the rest.")

    for w in warns:
        print(f"WARN {w}")
    for f in fails:
        print(f"FAIL {f}")
    print("PASS" if not fails else f"{len(fails)} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
