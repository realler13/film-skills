#!/usr/bin/env python3
"""Write the Flow cards (FLOW-PROMPTS.md) and the generate-now list (generate-now.json) from the take plan.

  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json \\
      --out-md 09-takes/flow/prompts/FLOW-PROMPTS.md --out-json 09-takes/generate-now.json
  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json --regen 09-takes/regen-02.json \\
      --takes-dir 09-takes/flow/out/ ...
  python3 make_flow_cards.py --inputs 06-production/shot-inputs.json --check      # check only, write nothing

Paths follow the film folder standard (film-project/references/layout.md): the take plan in 06-production/,
the take book in 09-takes/flow/prompts/, generate-now.json and regen-NN.json in 09-takes/, downloads in
09-takes/flow/out/raw/ under Flow's own names, and the id links <ID>-tNN.mp4 that film-takes' ingest makes in
09-takes/flow/out/. Run from the film root.

The take plan lives in 06-production/shot-inputs.json: one row per shot, and in each row a `take` object
whose schema film-motion owns (film-motion/references/take-plan.md). This script reads it and never writes
it. It makes a card for every row whose take.supplier is "flow", and a zero-credit card for "local", "code"
and "reuse" rows, so the book covers every shot; Seedance rows are skipped and counted (film-seedance). A row
is a list item, or the file may be {"shots": [...]}. `--file` reads a standalone JSON of rows in the same
shape, for a project without the package.

Fields read from each row: id; start and end (film frames, end exclusive) or editSeconds; title or place;
stillVerdict (optional: only GO, PASS or APPROVE reach the generate-now list without wait).
Fields read from row["take"], film-motion's names first (older flat names in brackets, still read):
  supplier          flow | local | code | reuse
  model             as the picker shows it, e.g. "Omni Flash 1.2"
  approach          start-frame (default) | start-end | continue | elements | local-edit | still-code-move | reuse | code
                    [start-only, local]
  batch             1 for the first five; batch 1 becomes the "run five first" list
  inputs            {still, endStill, references, fromTake}: start frame, end frame (start-end), element or
                    ingredient paths (elements; untested Nov 2026), the earlier take (continue)
                    [first, last, and inputs as a plain list of element paths]
  stillSha256       SHA-256 of the start frame the prompt was written from
  promptFile        a path to a text file holding the prompt [prompt: the text itself]
  secondsPerOutput  generated seconds per output (4, 6 or 8) [seconds]
  outputs           first-pass outputs (default 1)     retries   planned extra outputs (default 0)
                    [tries = outputs + retries, film 7's single field]
  rate              {amount, per: second | output, unit: credits | usd, read: the date and where}
                    [rate as a number per second; ratePerOutput]
  ceiling           if given it must cover (outputs + retries) x the price
  handleSeconds     seconds after the edit length (default 0); generated >= edit + handle [handle]
  post              what code adds in post, or "Use the captured action."
  reuse             reuse rows: {from, window}     render   code rows: {engine, frames, machine}
  Optional, for the card only: perGeneration (Flow's x4 option), useFrom (which seconds the cut uses),
  continuity (a list of continuity ids), checks (a list of things to see in each take).
Paths are looked up relative to the folder holding the inputs file, then its parent (the standard writes
them relative to the film root, which is the parent of 06-production/; film 7 wrote them relative to its
production/ folder); --root sets one folder instead. The take book's first-frame links are written relative
to the book's own folder.
A row with no take object but with film 7's flat fields (flow, tries, seconds, post) is read the same way.

Checks (exit 1 on any FAIL; nothing is written when a FAIL is found):
  - every prompt passes veo_prompt_check.py (same folder) with no FAIL;
  - generated seconds >= edit seconds + handle; seconds not in --lengths is a WARN;
  - start-end has a last frame; elements has inputs; continue and start-only have a first frame;
  - a given ceiling covers the planned outputs; the total with retries stays inside --budget;
  - a start frame whose SHA-256 differs from stillSha256 makes the prompt stale (Claude looks at the new
    still and rewrites or reconfirms the prompt, then the plan records the new hash);
  - a missing start frame is not a FAIL: the clip is listed with wait=true ("first frame queued").

generate-now.json lists the clips to run now: with --regen, only the clips in that list (written by
film-takes), each with its reason; without it, every paid Flow row that has no take on disk in --takes-dir
(09-takes/flow/out/; both <ID>-tNN.mp4 and an older film's <ID>-takeN.mp4 count). Clips of other suppliers
already in the file (film-seedance's) are kept; each Flow clip carries supplier "flow". film-books renders it
and computes nothing. The take names on each card (saveAs: the <ID>-tNN.mp4 links ingest will make) continue
the take numbers found in --takes-dir.
A regen clip runs that list's `takes` outputs (default 1) at its `length` (default the plan's seconds), with
its own ceiling; `startOnly` drops the end frame; it waits while `wait` is true, while `reason` is new-still
(until film-takes sets new-still-ok) or while film-takes' `state` is set and is not READY.

Exit status: 0 ok, 1 a check failed, 2 usage or input error. Standard library only.
"""
import argparse
import datetime
import hashlib
import importlib.util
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
    path = HERE / "veo_prompt_check.py"
    if not path.is_file():
        sys.exit(f"error: {path.name} not found beside this script")
    spec = importlib.util.spec_from_file_location("veo_prompt_check", path)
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
    s, f = divmod(int(frame), fps)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"


def num(v, default=0):
    if v is None or v == "":
        return default
    return float(v) if isinstance(v, (int, float, str)) and re.fullmatch(r"-?\d+(\.\d+)?", str(v)) else default


APPROACH_ALIASES = {"start-frame": "start-only", "local-edit": "local", "still-code-move": "code"}
FREE_SUPPLIERS = {"local", "code", "reuse"}
GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}


def normalise(t):
    """Map film-motion's take fields (references/take-plan.md there) onto the names used below.

    film-motion: approach start-frame | local-edit | still-code-move; inputs {still, endStill, references,
    fromTake}; secondsPerOutput; rate {amount, per, unit, read}; handleSeconds; reuse {from, window};
    render {engine, frames, machine}. The older flat names (first, last, seconds, rate as a number, handle)
    are still read."""
    t = dict(t)
    sup = str(t.get("supplier") or "flow").lower()
    t["supplier"] = sup
    ap = str(t.get("approach") or ("start-only" if sup == "flow" else sup)).lower()
    t["approach"] = APPROACH_ALIASES.get(ap, ap)
    inp = t.get("inputs")
    if isinstance(inp, dict):
        if inp.get("still"):
            t.setdefault("first", inp["still"])
        if inp.get("endStill"):
            t.setdefault("last", inp["endStill"])
        if inp.get("fromTake"):
            t.setdefault("fromTake", inp["fromTake"])
        t["inputs"] = list(inp.get("references") or [])
    if "secondsPerOutput" in t and "seconds" not in t:
        t["seconds"] = t["secondsPerOutput"]
    if "handleSeconds" in t and "handle" not in t:
        t["handle"] = t["handleSeconds"]
    rate = t.get("rate")
    if isinstance(rate, dict):
        amount = rate.get("amount")
        if str(rate.get("per", "second")).lower() == "output":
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


def take_of(row):
    """The take object (normalised), or one built from film 7's flat fields."""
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
    ap.add_argument("--takes-dir", help="folder of the id-linked takes (standard: 09-takes/flow/out/), to number new takes and leave out shots with a take")
    ap.add_argument("--title", default="Flow take book", help="heading of the take book")
    ap.add_argument("--prefix", default="", help="prefix of take names, e.g. 'FILM-' gives FILM-H020-t01.mp4")
    ap.add_argument("--pad", type=int, default=2, help="digits in the take number (default 2, the standard's -tNN)")
    ap.add_argument("--old-names", action="store_true",
                    help="an older film that saved <ID>-takeN.mp4 by hand: print names in that form")
    ap.add_argument("--raw-dir", default="09-takes/flow/out/raw/",
                    help="where the director saves downloads under Flow's own names (printed on each card)")
    ap.add_argument("--log", default="09-takes/log.md", help="the director's download log (printed on each card)")
    ap.add_argument("--fps", type=int, default=30, help="film frame rate for timecodes (default 30)")
    ap.add_argument("--lengths", default="4,6,8", help="generated lengths the picker offers (default 4,6,8)")
    ap.add_argument("--budget", type=float, help="credit cap for Flow; the total with retries must stay inside")
    ap.add_argument("--rate", type=float, help="default credits per generated second, for rows without a rate")
    ap.add_argument("--rate-date", default="", help="the day the rate was read from the picker, printed on the book")
    ap.add_argument("--run-first", type=int, default=5, help="how many paid clips to run first (default 5)")
    ap.add_argument("--min-words", type=int, default=60)
    ap.add_argument("--max-words", type=int, default=140)
    ap.add_argument("--allow", action="append", default=[], metavar="WORD",
                    help="passed to veo_prompt_check.py (e.g. --allow lens)")
    a = ap.parse_args()
    if not a.check and not (a.out_md or a.out_json):
        ap.error("give --out-md and/or --out-json, or --check")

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
    lengths = {float(x) for x in a.lengths.split(",") if x.strip()}
    checker = load_checker()
    allow = {w.lower() for w in a.allow}

    regen = {}
    if a.regen:
        r = json.loads(Path(a.regen).read_text(encoding="utf-8"))
        regen = r.get("clips", {}) if isinstance(r, dict) else {}
        if isinstance(regen, list):
            regen = {c.get("id") or c.get("clip"): c for c in regen}
    takes_dir = Path(a.takes_dir) if a.takes_dir else None

    fails, warns, skipped = [], [], 0
    cards, now = [], []
    tot = {"out1": 0, "sec1": 0.0, "cr1": 0.0, "outN": 0, "secN": 0.0, "crN": 0.0}

    for row in rows:
        if not isinstance(row, dict) or "id" not in row:
            continue
        sid = str(row["id"])
        t = take_of(row)
        if t is None or t["supplier"] not in {"flow"} | FREE_SUPPLIERS:
            skipped += 1  # Seedance rows (film-seedance) and rows without a take object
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
        outputs = int(num(t.get("outputs"), 1 if approach in PAID else 0))
        retries = int(num(t.get("retries"), 0))
        if "tries" in t and "outputs" not in t:
            outputs, retries = (1, int(num(t["tries"])) - 1) if num(t["tries"]) else (0, 0)
        paid = approach in PAID and outputs > 0

        prompt = t.get("prompt") or ""
        if not prompt and t.get("promptFile"):
            pf = at(t["promptFile"])
            if pf.is_file():
                prompt = pf.read_text(encoding="utf-8").strip()
            else:
                fails.append(f"{sid}: prompt file not found: {t['promptFile']}")
        prompt = " ".join(prompt.split())

        first = t.get("first") or t.get("still")
        first_path = at(first) if first else None
        have_first = bool(first_path and first_path.is_file())
        digest = sha256(first_path) if have_first else ""
        stale = bool(digest and t.get("stillSha256") and t["stillSha256"] != digest)

        words, verdict = len(prompt.split()), "no prompt"
        if paid:
            if not prompt:
                fails.append(f"{sid}: no prompt")
            else:
                n, found = checker.check(prompt, a.min_words, a.max_words, allow)
                bad = [m for lv, m in found if lv == "FAIL"]
                verdict = f"{n} words, " + ("FAIL" if bad else "ok")
                for m in bad:
                    fails.append(f"{sid}: prompt: {m}")
                for lv, m in found:
                    if lv == "WARN":
                        warns.append(f"{sid}: prompt: {m[:110]}")
            if not seconds:
                fails.append(f"{sid}: no generated seconds")
            elif lengths and seconds not in lengths:
                warns.append(f"{sid}: {seconds:g} s is not a length the picker offers ({a.lengths})")
            if seconds and edit and seconds + 1e-6 < edit + handle:
                fails.append(f"{sid}: generated {seconds:g} s is shorter than edit {edit:.2f} s + handle {handle:g} s")
            if not first:
                fails.append(f"{sid}: no start frame in the plan")
            if approach == "start-end" and not t.get("last"):
                fails.append(f"{sid}: start-end without a last frame")
            if t.get("last") and approach != "start-end":
                warns.append(f"{sid}: a last frame is given but the approach is {approach}; the card leaves it out")
            if approach == "elements" and not t.get("inputs"):
                fails.append(f"{sid}: elements without inputs")
            if approach == "elements":
                warns.append(f"{sid}: elements is untested (Nov 2026): run it as the one-clip trial in references/omni-modes.md")
            if stale:
                fails.append(f"{sid}: start frame changed since the prompt was written (stillSha256 differs): "
                             "look at the new still, rewrite or reconfirm the prompt, record the new hash")
            if have_first and not t.get("stillSha256"):
                warns.append(f"{sid}: no stillSha256 in the plan; the card records {digest[:12]}")

        rate = t.get("rate", a.rate)
        per_out = t.get("ratePerOutput")
        price = (num(per_out) if per_out is not None else (num(rate) * seconds if rate is not None else None))
        if paid and price is None:
            fails.append(f"{sid}: no rate (give take.rate, take.ratePerOutput or --rate)")
            price = 0.0
        price = price or 0.0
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
        n_now = outputs + retries if paid else 0
        if sid in regen:
            n_now = int(num(regen[sid].get("takes"), 1))
        mark = "take" if a.old_names else "t"
        save = [f"{a.prefix}{sid}-{mark}{str(done + i).zfill(a.pad)}.mp4" for i in range(1, max(n_now, 1) + 1)]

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
        mode = {"start-only": "start frame only, no last frame", "start-end": "start and end frame",
                "continue": "start frame = the earlier take's own join frame", "elements": "elements (untested)"}
        settings = (f"Frames to Video · {t.get('model') or 'the model the picker shows'} · "
                    f"{t.get('resolution', '720p')} · 16:9 · {seconds:g} s · {mode.get(approach, approach)} · "
                    f"sound off where offered" + (f" · x{t['perGeneration']} per generation" if t.get("perGeneration") else ""))
        card = {"id": sid, "title": title, "approach": approach, "paid": paid, "settings": settings,
                "first": first, "firstSha256": digest, "firstOnDisk": have_first, "last": t.get("last"),
                "inputs": t.get("inputs") or [], "prompt": prompt, "lint": verdict, "seconds": seconds,
                "editSeconds": round(edit, 3), "handle": handle, "outputs": outputs, "retries": retries,
                "ceiling": ceiling, "budgetLine": budget_line, "saveAs": save, "useFrom": t.get("useFrom") or "",
                "post": "" if str(t.get("post") or "").strip() in ("", "-", "\u2014") else t["post"], "continuity": t.get("continuity") or [], "checks": t.get("checks") or [],
                "start": start, "end": end, "stale": stale, "batch": t.get("batch"),
                "stillVerdict": row.get("stillVerdict", t.get("stillVerdict")), "rateRead": t.get("rateRead") or ""}
        verdict_ok = str(card["stillVerdict"] or "GO").upper() in GOOD_VERDICTS
        cards.append(card)

        if regen:
            if sid in regen:
                r = regen[sid]
                add = (r.get("add") or "").strip()
                closing = checker.NOTEXT.search(prompt)
                if add and closing:  # the closing line ("No dialogue, no singing. No text, ...") stays last
                    cut = closing.start()
                    lead = re.search(r"No dialogue, no singing\.\s*$", prompt[:cut], re.I)
                    if lead:
                        cut = lead.start()
                    joined = (prompt[:cut].rstrip() + " " + add + " " + prompt[cut:]).strip()
                else:
                    joined = (prompt + " " + add).strip()
                # the round's own numbers: takes, length and startOnly from the regen list
                r_len = num(r.get("length"), 0) or seconds
                r_price = (num(per_out) if per_out is not None else
                           (num(rate) * r_len if rate is not None else price))
                r_takes = max(n_now, 1)
                r_approach = "start-only" if r.get("startOnly") and approach == "start-end" else approach
                if seconds and r_len != seconds:
                    if edit and r_len + 1e-6 < edit + handle:
                        fails.append(f"{sid}: regen length {r_len:g} s is shorter than edit {edit:.2f} s + handle {handle:g} s")
                    if lengths and r_len not in lengths:
                        warns.append(f"{sid}: regen length {r_len:g} s is not a length the picker offers ({a.lengths})")
                r_settings = settings.replace(f" · {seconds:g} s · {mode.get(approach, approach)} ·",
                                              f" · {r_len:g} s · {mode.get(r_approach, r_approach)} ·")
                r_line = (f"{NUM.get(r_takes, r_takes)} {r_len:g}-second output{'s' if r_takes != 1 else ''} "
                          f"this round. Ceiling {r_takes * r_price:g} {t.get('unit') or 'credits'}.") if paid else budget_line
                state = str(r.get("state") or "").upper()
                item = dict(card, prompt=joined, reason=r.get("reason", ""),
                            why=r.get("why", ""), cites=r.get("note") or r.get("verdict") or "",
                            seconds=r_len, approach=r_approach, settings=r_settings,
                            last=None if r_approach != approach else card["last"],
                            outputs=r_takes, retries=0, ceiling=(r_takes * r_price) if paid else 0.0,
                            budgetLine=r_line,
                            wait=(bool(r.get("wait")) or not have_first or not verdict_ok
                                  or r.get("reason") == "new-still" or (bool(state) and state != "READY")))
                if add:
                    n, found = checker.check(item["prompt"], a.min_words, a.max_words, allow)
                    for lv, m in found:
                        if lv == "FAIL":
                            fails.append(f"{sid}: prompt with the regen clause: {m}")
                now.append(item)
        elif paid and done == 0:
            now.append(dict(card, reason="no-take", why="", cites="", wait=not have_first or not verdict_ok))

    for k in regen:
        if k not in {c["id"] for c in cards}:
            fails.append(f"{k}: in the regen list but not a Flow row of the plan")
    if a.budget is not None and tot["crN"] > a.budget + 1e-6:
        fails.append(f"budget: {tot['crN']:g} credits with retries is over the cap of {a.budget:g}")

    paid_cards = [c for c in cards if c["paid"]]
    batch1 = [c["id"] for c in paid_cards if str(c["batch"]) == "1"]
    first_run = batch1 or [c["id"] for c in paid_cards[: a.run_first]]
    summary = (f"{tot['out1']} first-pass outputs, {tot['sec1']:g} generated seconds, {tot['cr1']:g} credits. "
               f"With all planned retries: {tot['outN']} outputs, {tot['secN']:g} seconds, {tot['crN']:g} credits.")
    print(f"{len(cards)} Flow rows ({len(paid_cards)} paid), {skipped} rows of other suppliers skipped")
    print(summary)
    print(f"generate now: {len(now)} clip(s)" + (f", {sum(1 for c in now if c['wait'])} waiting for a start frame" if now else ""))
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if fails:
        print(f"{len(fails)} FAIL(s); nothing written")
        return 1
    if a.check:
        return 0

    built = datetime.date.today().isoformat()
    src_digest = sha256(src_path)
    rate_read = a.rate_date or next((c["rateRead"] for c in cards if c["rateRead"]), "")
    if a.out_md:
        L = [f"# {a.title}", "",
             f"Built {built} by make_flow_cards.py from `{src_path.name}` (SHA-256 {src_digest[:12]}). "
             "Do not edit by hand: change the take plan and rebuild.", "",
             "The director runs each card by hand in Google Flow. Paste only the quoted prompt. "
             "Sound off where the model offers it: the master is the only soundtrack, and the cut drops any sound "
             "Flow invents. Keep all takes.", "",
             summary + (f" Rates read from the picker: {rate_read}." if rate_read else
                        " Read the rates from the picker on the day and re-check before running."), "",
             f"Run these first ({len(first_run)}): {', '.join(first_run) or 'none'}. Look at them before running the rest.", "",
             "If Flow declines a frame or prompt, stop and tell Claude. Do not reword to get past a block.", ""]
        for c in cards:
            L.append(f"## {c['id']} · {c['title']}".rstrip(" ·"))
            L.append("")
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
                    L.append("- Elements, in this order: " + ", ".join(f"`{p}`" for p in c["inputs"]))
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
        out = {"_about": "Written by film-flow make_flow_cards.py; film-books renders it and computes nothing. "
                         "clips = what to run now; wait = true until the start frame is on disk.",
               "supplier": "flow", "built": built, "source": {"file": src_path.name, "sha256": src_digest},
               "regen": Path(a.regen).name if a.regen else None, "runFirst": first_run,
               "budget": {"firstPass": {"outputs": tot["out1"], "seconds": tot["sec1"], "credits": tot["cr1"]},
                          "withRetries": {"outputs": tot["outN"], "seconds": tot["secN"], "credits": tot["crN"]},
                          "cap": a.budget,
                          "rateDate": a.rate_date or next((c["rateRead"] for c in cards if c["rateRead"]), None)},
               "clips": [dict(c, supplier=c.get("supplier") or "flow") for c in now]}
        # Keep the clips another supplier's builder wrote (film-seedance merges its rows into this file).
        prev = Path(a.out_json)
        if prev.exists():
            try:
                kept = [c for c in json.loads(prev.read_text(encoding="utf-8")).get("clips", [])
                        if isinstance(c, dict) and str(c.get("supplier") or "flow").lower() != "flow"]
            except (ValueError, AttributeError):
                kept = []
            if kept:
                out["clips"] += kept
                print(f"kept {len(kept)} clips of other suppliers from {a.out_json}")
        write_atomic(a.out_json, json.dumps(out, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {a.out_json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
