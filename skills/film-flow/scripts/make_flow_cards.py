#!/usr/bin/env python3
"""Write the Flow cards (FLOW-PROMPTS.md) and the generate-now list (generate-now.json) from the take plan.

  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json --root . --budget "$CAP" \\
      --out-md 09-takes/flow/prompts/FLOW-PROMPTS.md --out-json 09-takes/generate-now.json
  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json --root . --regen 09-takes/regen-02.json \\
      --budget "$ROUND_CAP" --out-json 09-takes/generate-now.json
  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json --root . --budget "$CAP" --check

Run from the film root. This builds data only. The director runs approved cards by hand.
See film-motion/references/take-plan.md for the take schema, templates/flow-card.md.tmpl for
examples and references/card-guide.md for checks that require looking at the pictures.

Accept a list or {"shots": [...]}. Rows use id, title or place, start/end (exclusive) or editSeconds,
optional stillVerdict and a take object. Fields include supplier, approach, model, resolution, batch,
inputs, stillSha256, promptFile, outputs, retries, secondsPerOutput, handleSeconds, rate, ceiling,
perGeneration, post, useFrom, continuity, checks, render and reuse. Older flat fields still work.
Elements use inputs.references in attach order without a start frame. Frame modes use inputs.still,
plus inputs.endStill for start-end or inputs.fromTake for continue. A changed start hash stops the build.
The book includes local, code and reuse rows, but only actionable Flow rows go into clips.
Without a cap, hold all Flow work. Waiting cards stay in waiting. Existing clips of other suppliers are preserved.
--regen selects exactly its clips (even when empty). The cap then applies to that round,
including waits, using its takes, length, startOnly and added prompt clause.
A paid card of a shot in a built set must attach its blockout guide render (film-blockout check_cameras.py
--cards; director, 13 Dec 2026): last in the ingredients, or on the still's card for frame modes, unless the row
carries "guideWaived". A failed check leaves the book and list unchanged. No script here submits a generation.

Exit status: 0 ok, 1 a check failed, 2 usage or input error. Standard library only.
"""
import argparse
import datetime
import hashlib
import importlib.util
import math
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APPROACHES = {"start-only", "start-end", "continue", "elements", "reuse", "code", "local"}
PAID = {"start-only", "start-end", "continue", "elements"}
NUM = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight"}


def load_checker():
    path = HERE / "flow_prompt_check.py"
    if not path.is_file():
        sys.exit(f"error: {path.name} not found beside this script")
    spec = importlib.util.spec_from_file_location("flow_prompt_check", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def tc(frame, fps):
    s, f = divmod(int(frame), round(fps))   # timecode counts whole frames (23.976 counts as 24)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"


def num(v, default=0):
    if v is None or v == "":
        return default
    return float(v) if isinstance(v, (int, float, str)) and re.fullmatch(r"-?\d+(\.\d+)?", str(v)) else default


APPROACH_ALIASES = {"ingredients": "elements", "start-frame": "start-only", "local-edit": "local", "still-code-move": "code"}
FREE_SUPPLIERS = {"local", "code", "reuse"}
GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}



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

def normalise(t):
    """Map film-motion's take fields (references/take-plan.md there) onto the names used below.

    film-motion: approach start-frame | local-edit | still-code-move; inputs {still, endStill, references,
    fromTake}; secondsPerOutput; rate {amount, per, unit, read}; handleSeconds; reuse {from, window};
    render {engine, frames, machine}. The older flat names (first, last, seconds, rate as a number, handle)
    are still read."""
    t = dict(t)
    sup = str(t.get("supplier") or "flow").lower()
    t["supplier"] = sup
    inp = t.get("inputs")
    refs = inp.get("references") if isinstance(inp, dict) else inp
    default = ("elements" if refs else "start-only") if sup == "flow" else sup
    ap = str(t.get("approach") or default).lower()
    t["approach"] = APPROACH_ALIASES.get(ap, ap)
    if isinstance(inp, dict):
        if inp.get("still"):
            t.setdefault("first", inp["still"])
        if inp.get("endStill"):
            t.setdefault("last", inp["endStill"])
        if inp.get("fromTake"):
            t.setdefault("fromTake", inp["fromTake"])
        t["inputs"] = inp.get("references") or []
    if "secondsPerOutput" in t and "seconds" not in t:
        t["seconds"] = t["secondsPerOutput"]
    if "handleSeconds" in t and "handle" not in t:
        t["handle"] = t["handleSeconds"]
    rate = t.get("rate")
    if isinstance(rate, dict):
        amount = rate.get("amount")
        t["rateBasis"] = str(rate.get("per", "second")).lower()
        if t["rateBasis"] == "output":
            t["ratePerOutput"] = amount
            t.pop("rate")
        else:
            t["rate"] = amount
        t["unit"] = rate.get("unit") or "credits"
        t["rateRead"] = rate.get("read") or ""
    if isinstance(t.get("reuse"), dict):
        r = t["reuse"]
        t["reuse"] = ", ".join(str(x) for x in (r.get("from"), r.get("window")) if x)
    if isinstance(t.get("render"), dict):
        r = t["render"]
        t["render"] = ", ".join(f"{k} {r[k]}" for k in ("engine", "frames", "machine") if r.get(k))
    return t


def find_project(start):
    """The film root: the nearest folder at or above start holding project.json (None for a standalone file)."""
    for d in [Path(start).resolve(), *Path(start).resolve().parents][:4]:
        if (d / "project.json").is_file():
            return d
    return None


def guide_problems(start, ids):
    """The blockout guide rule (director, 13 Dec 2026): every paid card of a shot in a built set attaches its
    guide render (ingredients: last in inputs; frames: the still's card), unless the row says guideWaived.
    Runs film-blockout's check_cameras.py --cards, found as check_gates.py finds it."""
    proj = find_project(start)
    if not proj or not ids:
        return []
    try:
        pj = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pj = {}
    paths = pj.get("paths") or {}
    bdir = proj / paths.get("blockouts", "06-production/blockouts")
    if not bdir.is_dir() or not any((d / f"{d.name}.json").is_file() for d in bdir.iterdir() if d.is_dir()):
        return []
    cands = []
    if (pj.get("blockout") or {}).get("scripts"):
        cands.append(proj / pj["blockout"]["scripts"] / "check_cameras.py")
    cands += [proj / paths.get("src", "src") / "blockouts" / "check_cameras.py",
              HERE.parents[1] / "film-blockout" / "scripts" / "check_cameras.py"]
    script = next((c for c in cands if c.is_file()), None)
    if not script:
        return ["blockouts exist but film-blockout's check_cameras.py was not found: the guide renders cannot be checked"]
    import subprocess
    r = subprocess.run([sys.executable, str(script), str(proj), "--cards", "--json", "--ids", *ids],
                       capture_output=True, text=True, timeout=900)
    try:
        data = json.loads(r.stdout) if r.returncode in (0, 1) else None
    except ValueError:
        data = None
    if data is None:
        return [f"check_cameras.py failed to run (exit {r.returncode}): {(r.stderr or r.stdout).strip()[:300]}"]
    return [f"{p.get('shot') or '-'}: blockout {p.get('kind')}: {p.get('why')}" for p in data.get("problems") or []]


def take_of(row):
    """Read the take object or the legacy flat fields."""
    t = row.get("take")
    if isinstance(t, dict):
        return normalise(t)
    if "flow" in row:
        tries = int(num(row.get("tries"), 0))
        return {"supplier": "flow", "model": row.get("model", ""), "approach": "start-only" if tries else "local",
                "first": row.get("firstFrame") or f"08-frames/out/current/{row['id']}-start.png", "prompt": row["flow"],
                "seconds": row.get("seconds"), "outputs": 1 if tries else 0, "retries": max(tries - 1, 0),
                "post": row.get("post"), "useFrom": row.get("cut")}
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--inputs", help="the take plan (standard: 06-production/shot-inputs.json)")
    src.add_argument("--file", help="a standalone JSON of rows in the same shape")
    ap.add_argument("--root", help="folder that card paths are relative to (default: the inputs file's folder, then its parent)")
    ap.add_argument("--out-md", help="write the take book here (standard: 09-takes/flow/prompts/FLOW-PROMPTS.md)")
    ap.add_argument("--out-json", help="write the generate-now list here (standard: 09-takes/generate-now.json)")
    ap.add_argument("--check", action="store_true", help="run the checks and print the budget; write nothing")
    ap.add_argument("--regen", help="a regeneration list from film-takes (09-takes/regen-NN.json): generate only these")
    ap.add_argument("--takes-dir", default="09-takes/flow/out", help="folder of the id-linked takes (standard: 09-takes/flow/out/), to number new takes and leave out shots with a take")
    ap.add_argument("--title", default="Flow take book", help="heading of the take book")
    ap.add_argument("--prefix", default="", help="prefix of take names, e.g. 'FILM-' gives FILM-H020-t01.mp4")
    ap.add_argument("--pad", type=int, default=2, help="digits in the take number (default 2, the standard's -tNN)")
    ap.add_argument("--old-names", action="store_true",
                    help="an older film that saved <ID>-takeN.mp4 by hand: print names in that form")
    ap.add_argument("--raw-dir", default="09-takes/flow/out/raw/",
                    help="where the director saves downloads under Flow's own names (printed on each card)")
    ap.add_argument("--log", default="09-takes/log.md", help="the director's download log (printed on each card)")
    ap.add_argument("--fps", type=float, default=30, help="film frame rate for timecodes (default 30; 23.976 works)")
    ap.add_argument("--lengths", default="3,4,5,6,7,8,9,10", help="comma-separated seconds to check against (default studio range 3 to 10)")
    ap.add_argument("--budget", type=float, help="credit cap for the plan with retries or, with --regen, the requested round")
    ap.add_argument("--rate", type=float, help="default credits per generated second, for rows without a rate")
    ap.add_argument("--rate-date", default="", help="the day the rate was read from the picker, printed on the book")
    ap.add_argument("--run-first", type=int, default=5, help="how many paid clips to run first (default 5)")
    ap.add_argument("--min-words", type=int, default=60)
    ap.add_argument("--max-words", type=int, help="override both prompt limits (frames 140, ingredients 470)")
    ap.add_argument("--allow", action="append", default=[], metavar="WORD",
                    help="passed to flow_prompt_check.py (e.g. --allow lens)")
    a = ap.parse_args()
    if not a.check and not (a.out_md or a.out_json):
        ap.error("give --out-md and/or --out-json, or --check")

    if a.min_words < 1 or (a.max_words is not None and a.max_words < a.min_words):
        ap.error("word limits must be positive and in order")
    if a.fps <= 0 or a.run_first <= 0 or a.pad <= 0:
        ap.error("fps, run-first and pad must be positive")
    if a.budget is not None and (not math.isfinite(a.budget) or a.budget < 0):
        ap.error("budget must be a non-negative number")
    src_path = Path(a.inputs or a.file)
    try:
        data = json.loads(src_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"error: cannot read {src_path}: {e}", file=sys.stderr)
        return 2
    rows = data.get("shots") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        print("error: expected a list of rows or {\"shots\": [...]}", file=sys.stderr)
        return 2
    root = Path(a.root) if a.root else src_path.resolve().parent

    def at(rel):
        """A plan path on disk: under --root, or under the inputs folder and then its parent."""
        if a.root or (root / rel).exists():
            return root / rel
        up = root.parent / rel
        return up if up.exists() else root / rel
    try:
        lengths = {float(x) for x in a.lengths.split(",") if x.strip()}
    except ValueError:
        ap.error("lengths must be comma-separated numbers")
    if any(not math.isfinite(n) or n <= 0 for n in lengths) or (a.rate is not None and (not math.isfinite(a.rate) or a.rate < 0)):
        ap.error("use positive finite lengths and a non-negative finite rate")
    if a.budget is None:
        print("WARN  no cap. Hold Flow cards until a budget is recorded")
    sys.dont_write_bytecode = True  # --check must not create a cache beside the checker
    checker = load_checker()
    allow = {w.lower() for w in a.allow}

    regen = {}
    if a.regen:
        try:
            r = json.loads(Path(a.regen).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            ap.error(f"cannot read regeneration list: {exc}")
        if not isinstance(r, dict) or not isinstance(r.get("clips"), (dict, list)):
            ap.error("expected a regeneration list with clips")
        clips = r["clips"]
        for key, entry in (clips.items() if isinstance(clips, dict) else enumerate(clips)):
            if not isinstance(entry, dict):
                ap.error("each regeneration entry must be an object")
            sid = key if isinstance(clips, dict) else entry.get("id") or entry.get("clip")
            if not sid or str(sid) in regen:
                ap.error(f"missing or duplicate regeneration id: {sid}")
            regen[str(sid)] = entry
    takes_dir = at(a.takes_dir) if a.takes_dir else None

    fails, warns, skipped = [], [], 0
    cards, now = [], []
    tot = {"out1": 0, "sec1": 0.0, "cr1": 0.0, "outN": 0, "secN": 0.0, "crN": 0.0}

    seen, other = set(), set()
    for row in rows:
        if not isinstance(row, dict) or row.get("id") is None or not str(row["id"]).strip():
            fails.append("missing shot id")
            continue
        sid = str(row["id"])
        if sid in seen:
            fails.append(f"{sid}: duplicate shot id")
            continue
        seen.add(sid)
        t = take_of(row)
        if t is None or t["supplier"] not in {"flow"} | FREE_SUPPLIERS:
            if t:   # any other paid supplier: its rows in a shared regen list are not Flow work
                other.add(sid)
            skipped += 1
            continue
        approach = t["approach"]
        if t["supplier"] in FREE_SUPPLIERS and approach not in ("local", "code", "reuse"):
            fails.append(f"{sid}: supplier {t['supplier']} with approach '{approach}'")
            continue
        if approach not in APPROACHES:
            fails.append(f"{sid}: unknown approach '{approach}'")
            continue
        start, end = row.get("start"), row.get("end")
        edit = num(t.get("editSeconds") or row.get("editSeconds"), 0)
        if not edit and isinstance(start, int) and isinstance(end, int):
            edit = (end - start) / a.fps
        handle = num(t.get("handle"), 0)
        seconds = num(t.get("seconds"), 0)
        default_outputs = 2 if approach == "elements" else int(approach in PAID)
        outputs = int(num(t.get("outputs"), default_outputs))
        retries = int(num(t.get("retries"), 0))
        if "tries" in t and "outputs" not in t:
            outputs, retries = (1, int(num(t["tries"])) - 1) if num(t["tries"]) else (0, 0)
        if any(k in t and (num(t[k], -1) < 0 or num(t[k], -1) % 1)
               for k in ("outputs", "retries", "tries")):
            fails.append(f"{sid}: output counts must be non-negative integers")
        paid = approach in PAID and outputs > 0
        if (not paid and (outputs or retries)) or handle < 0 or edit < 0:
            fails.append(f"{sid}: check the edit, handle and planned outputs")
        if sid in regen and not paid:
            fails.append(f"{sid}: cannot regenerate a zero-try row")
        elif approach in PAID and outputs < 1:
            fails.append(f"{sid}: a paid {approach} row needs at least one output (check_take_plan.py says the same)")

        prompt = t.get("prompt") or ""
        if not prompt and t.get("promptFile"):
            pf = at(t["promptFile"])
            if pf.is_file():
                prompt = pf.read_text(encoding="utf-8").strip()
            else:
                fails.append(f"{sid}: prompt file not found: {t['promptFile']}")
        prompt = " ".join(prompt.split())

        first = t.get("first") or t.get("still") or row.get("still")
        if isinstance(first, dict):
            first = first.get("file")
        ingredients = approach == "elements"
        refs = t.get("inputs") or []
        if not isinstance(refs, list) or any(not isinstance(p, str) or not p.strip() for p in refs):
            fails.append(f"{sid}: inputs.references must list file paths")
            continue
        if not ingredients and paid and refs:
            fails.append(f"{sid}: choose ingredients or frames, never both")
        tags = list(dict.fromkeys(checker.ASSET.findall(prompt)))
        tagged = [p for p in refs if not re.search(r"-guide(-r\d+)?\.(png|jpe?g|webp)$", p)]   # the guide is named in words, not tagged
        if ingredients and paid and len(tags) != len(tagged):
            warns.append(f"{sid}: match each ingredient to one @asset tag in attach order")
        if ingredients and len(refs) > 5:
            warns.append(f"{sid}: explain the extra references on the card. Check for drift")
        first_path = at(first) if first else None
        have_first = bool(first_path and first_path.is_file())
        digest = sha256(first_path) if have_first else ""
        expected = str(t.get("stillSha256") or "").lower().removeprefix("sha256:")
        stale = bool(digest and expected and expected != digest)

        last = t.get("last") if approach == "start-end" else None
        attachments = refs if ingredients else [p for p in (first, last) if p]
        missing = [p for p in attachments if not at(p).is_file()]
        verdict = "no prompt"
        if paid:
            if isinstance(row.get("take"), dict) and edit <= 0:
                fails.append(f"{sid}: give the positive edit length or frame range")
            if not prompt:
                fails.append(f"{sid}: no prompt")
            else:
                n, found = checker.check(prompt, a.min_words, a.max_words, allow, ingredients)
                bad = [m for lv, m in found if lv == "FAIL"]
                verdict = f"{n} words, " + ("FAIL" if bad else "ok")
                for m in bad:
                    fails.append(f"{sid}: prompt: {m}")
                for lv, m in found:
                    if lv == "WARN":
                        warns.append(f"{sid}: prompt: {m[:110]}")
            if seconds <= 0:
                fails.append(f"{sid}: no generated seconds")
            elif lengths and seconds not in lengths:
                warns.append(f"{sid}: {seconds:g} s is outside the configured lengths ({a.lengths}). Confirm in the picker")
            if seconds and seconds + 1e-6 < edit + handle:
                fails.append(f"{sid}: generated {seconds:g} s is shorter than edit {edit:.2f} s + handle {handle:g} s")
            if not ingredients and not first:
                fails.append(f"{sid}: no start frame in the plan")
            if ingredients and (first or t.get("last") or expected or row.get("stillPlanned") is True):
                fails.append(f"{sid}: ingredients use references without first or last frames")
            if approach == "continue" and not t.get("fromTake"):
                fails.append(f"{sid}: record the earlier take and join frame in inputs.fromTake")
            if t.get("resolution", "720p") != "720p":
                fails.append(f"{sid}: plan Flow at 720p (360p hid faces and props; 1080p and 4K are upscales, made after the final lock)")
            if re.search(r"\bveo\b", str(t.get("model", "")), re.I):
                fails.append(f"{sid}: retired studio model. Confirm the Omni picker entry and re-quote")
            if approach == "start-end" and not t.get("last"):
                fails.append(f"{sid}: start-end without a last frame")
            if t.get("last") and approach != "start-end":
                warns.append(f"{sid}: a last frame is given but the approach is {approach}; the card leaves it out")
            if ingredients and not refs:
                fails.append(f"{sid}: elements without inputs.references")
            if missing and not (approach == "start-end" and regen.get(sid, {}).get("startOnly") and have_first):
                warns.append(f"{sid}: waiting for files: {', '.join(missing)}")
            if stale:
                fails.append(f"{sid}: start frame changed since the prompt was written (stillSha256 differs): "
                             "look at the new still, rewrite or reconfirm the prompt, record the new hash")
            if have_first and not t.get("stillSha256"):
                warns.append(f"{sid}: no stillSha256 in the plan: held until it is recorded (the file is {digest[:12]}…)")

        rate = t.get("rate", a.rate)
        per_out = t.get("ratePerOutput")
        if paid:
            if t.get("unit", "credits") != "credits" or t.get("rateBasis", "second") not in ("second", "output"):
                fails.append(f"{sid}: use Flow credits per second or per output")
            basis = per_out if per_out is not None else rate
            if basis is not None and num(basis, -1) < 0:
                fails.append(f"{sid}: invalid rate")
            if seconds > 10 and per_out is None:
                fails.append(f"{sid}: tiered pricing beyond 10 s needs the full quoted rate per output")
        price = (num(per_out) if per_out is not None else (num(rate) * seconds if rate is not None else None))
        if paid and price is None:
            fails.append(f"{sid}: no rate (give take.rate, take.ratePerOutput or --rate)")
            price = 0.0
        price = price or 0.0
        rate_read = t.get("rateRead") or a.rate_date
        model = str(t.get("model") or "").strip()
        has_quote = bool(price and str(rate_read).strip() and model and "<" not in model)
        if paid and not has_quote:
            warns.append(f"{sid}: hold until the model and positive dated picker quote are recorded")
        ceiling = (outputs + retries) * price
        if paid and t.get("ceiling") is not None and num(t["ceiling"]) + 1e-6 < ceiling:
            fails.append(f"{sid}: ceiling {num(t['ceiling']):g} is below the planned {ceiling:g} credits")
        if paid:
            tot["out1"] += outputs
            tot["sec1"] += outputs * seconds
            tot["cr1"] += outputs * price
            tot["outN"] += outputs + retries
            tot["secN"] += (outputs + retries) * seconds
            tot["crN"] += ceiling

        # take numbers already on disk
        done = 0
        if takes_dir and takes_dir.is_dir():
            pat = re.compile(rf"^{re.escape(a.prefix + sid)}-t(?:ake)?(\d+)\.mp4$")
            done = max([int(m.group(1)) for f in takes_dir.iterdir() if (m := pat.match(f.name))] or [0])
        n_now = outputs if paid else 0
        if sid in regen:
            requested = num(regen[sid].get("takes", 1), -1)
            if requested < 1 or requested % 1:
                fails.append(f"{sid}: regen takes must be a positive integer")
                continue
            n_now = int(requested)
        mark = "take" if a.old_names else "t"
        save = [f"{a.prefix}{sid}-{mark}{str(done + i).zfill(a.pad)}.mp4" for i in range(1, n_now + 1)]

        title = row.get("title") or row.get("place") or ""
        if approach == "local":
            budget_line = "Local edit. Zero paid tries or generated seconds."
        elif approach == "reuse":
            budget_line = f"Reuse of {t.get('reuse', 'an existing clip')}. Zero paid tries."
        elif approach == "code":
            budget_line = f"Code. Zero credits. Render: {t.get('render', 'not recorded')}."
        else:
            budget_line = (f"{NUM.get(outputs, outputs)} {seconds:g}-second output{'s' if outputs != 1 else ''}, "
                           f"up to {outputs + retries} total. Ceiling {ceiling:g} {t.get('unit') or 'credits'}.")
        def card_settings(method, length, count, cost):
            mode = {"start-only": "Frames to Video · start only", "start-end": "Frames to Video · start and end",
                    "continue": "Frames to Video · extracted join frame", "elements": "Ingredients · no first frame"}
            multiple = int(num(t.get("perGeneration", 1), -1))
            if paid and (isinstance(t.get("perGeneration"), bool) or multiple < 1
                         or multiple != num(t.get("perGeneration", 1)) or count % multiple
                         or (not a.regen and retries % multiple)):
                fails.append(f"{sid}: perGeneration must divide the number of outputs and the retries")
            return (f"Flow · video · {t.get('model') or 'confirm picker model'} · {mode.get(method, method)} · "
                    f"720p · {t.get('aspectRatio') or t.get('aspect') or '16:9'} · {length:g} s · {count} output{'s' if count != 1 else ''} · "
                    f"sound off where offered · {cost:g} credits"
                    + (f" · x{multiple} per generation" if multiple > 1 else ""))

        settings = card_settings(approach, seconds, outputs, outputs * price) if paid else ""
        card = {"id": sid, "title": title, "approach": approach, "paid": paid, "settings": settings,
                "model": model, "unit": t.get("unit") or "credits",
                "first": first, "firstSha256": digest, "firstOnDisk": have_first, "last": last,
                "fromTake": t.get("fromTake"), "tags": tags if ingredients else [], "missing": missing,
                "inputs": t.get("inputs") or [], "prompt": prompt, "lint": verdict, "seconds": seconds,
                "editSeconds": round(edit, 3), "handle": handle, "outputs": outputs, "retries": retries,
                "ceiling": ceiling, "budgetLine": budget_line, "saveAs": save, "rawDir": a.raw_dir, "renameOnSave": bool(a.old_names), "useFrom": t.get("useFrom") or "",
                "post": "" if str(t.get("post") or "").strip() in ("", "-", "\u2014") else t["post"], "continuity": t.get("continuity") or [], "checks": t.get("checks") or [],
                "start": start, "end": end, "stale": stale, "batch": t.get("batch"),
                "stillVerdict": still_verdict(row, t), "rateRead": rate_read}
        verdict_ok = str(card["stillVerdict"] or ("GO" if ingredients else "")).upper() in GOOD_VERDICTS
        if paid and not verdict_ok:
            warns.append(f"{sid}: hold for input approval")
        hold = (not verdict_ok or not has_quote or a.budget is None or (not ingredients and not expected)
                or bool(t.get("wait") or t.get("stale") or t.get("problems"))
                or bool(row.get("wait") or row.get("stale") or row.get("problems"))
                or disposed(row) or disposed(row.get("still")) or disposed(t))
        card["wait"] = paid and (bool(missing) or hold)
        cards.append(card)

        if a.regen:
            if sid in regen:
                r = regen[sid]
                add = (r.get("add") or "").strip()
                cut = checker.closing_start(prompt)
                joined = " ".join(p for p in (prompt[:cut].strip(), add, prompt[cut:].strip()) if p)
                if ingredients and list(dict.fromkeys(checker.ASSET.findall(joined))) != tags:
                    fails.append(f"{sid}: new repair references need an updated attachment list and prompt")
                r_len = num(r.get("length"), seconds if "length" not in r else -1)
                if r_len <= 0 or r_len + 1e-6 < edit + handle:
                    fails.append(f"{sid}: regen length {r_len:g} s must cover edit {edit:.2f} s + handle {handle:g} s")
                if lengths and r_len not in lengths:
                    warns.append(f"{sid}: confirm regen length {r_len:g} s in the picker")
                if r_len != seconds and (per_out is not None or r_len > 10):
                    fails.append(f"{sid}: re-quote the full output for the new length in the plan")
                cost = n_now * (price if per_out is not None else num(rate) * r_len)
                if t.get("ceiling") is not None and cost > num(t["ceiling"]) + 1e-6:
                    fails.append(f"{sid}: round cost {cost:g} exceeds the row ceiling. Update the approved plan")
                drop_end = r.get("startOnly") and approach == "start-end"
                if drop_end and re.search(r"\b(last|end) frame\b", joined, re.I):
                    fails.append(f"{sid}: startOnly drops the end frame, but the prompt still names it; rewrite the prompt")
                method = "start-only" if drop_end else approach
                needed = ([first] if not have_first else []) if drop_end else missing
                state = str(r.get("state") or "").upper()
                cite = r.get("note") or r.get("verdict")
                if not cite:
                    fails.append(f"{sid}: cite the repair note or verdict")
                ready = r.get("reason") in ("take-failed", "new-still-ok", "no-take") and state in ("", "READY")
                item = dict(card, prompt=joined, reason=r.get("reason", ""),
                            why=r.get("why", ""), cites=cite, seconds=r_len, approach=method,
                            settings=card_settings(method, r_len, n_now, cost), missing=needed,
                            last=None if drop_end else last, outputs=n_now, retries=0, ceiling=cost,
                            budgetLine=f"This round, {n_now} × {r_len:g} s at a total of {cost:g} credits.",
                            wait=bool(r.get("wait") or needed or hold or not ready))
                if add:
                    n, found = checker.check(joined, a.min_words, a.max_words, allow, ingredients)
                    item["lint"] = f"{n} words, ok"
                    for lv, m in found:
                        if lv in ("FAIL", "WARN"):
                            (fails if lv == "FAIL" else warns).append(f"{sid}: repair prompt: {m}")
                now.append(item)
        elif paid and done == 0:
            now.append(dict(card, reason="no-take", why="", cites=""))

    supplied = other | {c["id"] for c in cards}
    for k in regen:
        if k not in supplied:
            fails.append(f"{k}: in the regen list but not a supplied shot of the plan")
    if a.regen:
        for suffix in ("1", "N"):
            tot["out" + suffix] = sum(c["outputs"] for c in now)
            tot["sec" + suffix] = sum(c["seconds"] * c["outputs"] for c in now)
            tot["cr" + suffix] = sum(c["ceiling"] for c in now)
    guide_ids = [c["id"] for c in now] if a.regen else [c["id"] for c in cards if c["paid"]]
    fails += guide_problems(root, guide_ids)
    if a.budget is not None and tot["crN"] > a.budget + 1e-6:
        fails.append(f"budget: {tot['crN']:g} credits is over the cap of {a.budget:g}")

    kept = {}
    if a.out_json and Path(a.out_json).exists():
        try:
            kept = json.loads(Path(a.out_json).read_text(encoding="utf-8"))
            if isinstance(kept, list):
                kept = {"clips": kept}
            if not isinstance(kept, dict) or "clips" not in kept:
                ap.error("existing generate-now file has no clips list")
            for key in ("clips", "waiting"):
                group = kept.get(key, [])
                if not isinstance(group, list) or any(not isinstance(c, dict) for c in group):
                    ap.error(f"invalid existing {key} list")
                kept[key] = [c for c in group if str(c.get("supplier") or "flow").lower() != "flow"]
        except (ValueError, OSError) as exc:
            ap.error(f"cannot preserve other suppliers: {exc}")
    ready = [dict(c, supplier="flow") for c in now if not c["wait"]]
    waiting = [dict(c, supplier="flow") for c in now if c["wait"]]
    paid_cards = [c for c in cards if c["paid"]]
    ready_ids = {c["id"] for c in ready}
    batch1 = [c for c in ready if str(c["batch"]) == "1"]
    first_run = [c["id"] for c in (batch1 or ready)[:a.run_first]]
    summary = (f"{tot['out1']} first-pass outputs, {tot['sec1']:g} generated seconds, {tot['cr1']:g} credits. "
               f"With all planned retries: {tot['outN']} outputs, {tot['secN']:g} seconds, {tot['crN']:g} credits.")
    if a.regen:
        summary = f"Repair round including holds, {tot['outN']} outputs, {tot['secN']:g} seconds, {tot['crN']:g} credits."
    print(f"{len(cards)} Flow rows ({len(paid_cards)} paid), {skipped} rows of other suppliers skipped")
    print(summary)
    print(f"generate now: {len(ready)} Flow clip(s), {len(waiting)} held")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if fails:
        print(f"{len(fails)} FAIL(s). Nothing written. Do not run a previous list.")
        return 1
    if a.check:
        return 0

    built = datetime.date.today().isoformat()
    src_digest = sha256(src_path)
    book = now if a.regen else cards
    rate_read = ", ".join(sorted({str(c["rateRead"]) for c in book if c["paid"] and c["rateRead"]}))
    if a.out_md:
        L = [f"# {a.title}", "", summary, "",
             f"Review these first ({len(first_run)}) · {', '.join(first_run) or 'none'}. Inspect before continuing.", "",
             f"Built {built} from `{src_path.name}` (SHA-256 {src_digest[:12]}). Change the plan and rebuild.",
             f"Picker quote · {rate_read or 'pending'}. Cap · {a.budget if a.budget is not None else 'pending'}.", "",
             "Use the approved generate-now list. The director pastes only the quoted text. Keep all takes. "
             "Discard take audio. Stop and report a refusal.", ""]
        for c in book:
            L.append(f"## {c['id']} · {c['title']}".rstrip(" ·"))
            L.append("")
            if c["wait"]:
                L += ["**Held. Check inputs, review, quote and cap.**", ""]
            elif c["paid"] and c["id"] not in ready_ids:
                L += ["**Already downloaded.**", ""]
            if c.get("cites"):
                L += [f"Repair · {c['cites']} · {c['why']}", ""]
            where = ""
            if isinstance(c["start"], int) and isinstance(c["end"], int):
                where = (f" · Master {tc(c['start'], a.fps)}, frames {c['start']} to {c['end'] - 1} · "
                         f"{c['editSeconds']:.3f} seconds in the edit")
            link = c["first"]
            if c["firstOnDisk"] and c["first"]:
                link = Path(os.path.relpath(at(c["first"]).resolve(), Path(a.out_md).resolve().parent)).as_posix()
            first_txt = f"[First frame]({link})" if c["firstOnDisk"] else ("First frame queued" if c["first"] else "")
            head = (first_txt + where).lstrip(" ·")
            L += ([head + ".", ""] if head else []) + [c["budgetLine"], ""]
            if c["paid"]:
                L.append(f"- Settings: {c['settings']}")
                if c["last"] and c["approach"] == "start-end":
                    L.append(f"- End frame: `{c['last']}` (an edit of this clip's own start frame: one change)")
                if c["inputs"]:
                    L.append("- Attach in order · " + ", ".join(f"`{p}`" for p in c["inputs"]))
                if c["fromTake"]:
                    L.append(f"- Join frame · {c['fromTake']}")
                if c["firstSha256"]:
                    L.append(f"- Start frame SHA-256: `{c['firstSha256'][:16]}`; the prompt was written from this file")
                if a.old_names:
                    L.append("- Save as: " + ", ".join(f"`{s}`" for s in c["saveAs"]) + f"; log every take in `{a.log}`")
                else:
                    L.append(f"- Downloads: save into `{a.raw_dir}` under Flow's own names; ingest links them as "
                             + ", ".join(f"`{s}`" for s in c["saveAs"]) + f"; log every take in `{a.log}`")
                if c["useFrom"]:
                    L.append(f"- What the cut uses: {c['useFrom']}")
                if c["continuity"]:
                    L.append("- Continuity: " + ", ".join(f"`{x}`" for x in c["continuity"]))
                L.append(f"- Lint: {c['lint']}")
                L.append("")
            if c["prompt"]:
                if not c["paid"]:
                    L += ["Contingency prompt, outside the budget:", ""]
                L += ["> " + c["prompt"], ""]
            if c["paid"] or c["post"]:
                L += [f"In post: {c['post'] or 'Use the captured action.'}", ""]
            if c["paid"] and c["checks"]:
                L += ["Check each take:", ""] + [f"- [ ] {x}" for x in c["checks"]] + [""]
        write_atomic(a.out_md, "\n".join(L).rstrip() + "\n")
        print(f"wrote {a.out_md}")
    if a.out_json:
        out = {**kept, "_about": "Flow's budget covers Flow only. Run approved clips. Keep waiting rows off the page.",
               "supplier": "flow", "built": built, "source": {"file": src_path.name, "sha256": src_digest},
               "regen": Path(a.regen).name if a.regen else None, "runFirst": first_run,
               "budget": {"firstPass": {"outputs": tot["out1"], "seconds": tot["sec1"], "credits": tot["cr1"]},
                          "withRetries": {"outputs": tot["outN"], "seconds": tot["secN"], "credits": tot["crN"]},
                          "cap": a.budget,
                          "rateDate": rate_read or None},
               "clips": ready + kept.get("clips", []), "waiting": waiting + kept.get("waiting", [])}
        write_atomic(a.out_json, json.dumps(out, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {a.out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
