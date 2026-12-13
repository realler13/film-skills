#!/usr/bin/env python3
"""Audit a film board before it goes to the director and before anything is paid.

The board is one JSON file with a row per shot (see templates/board.json.tmpl).
The gates are adapted from the Claudia kit's board audit (MIT, claudia.gallery)
and generalised: any lead, any sound, any take lengths.

Gates (an ERROR fails the audit):
  tile        the shots cover [0, duration) with no gap and no overlap
  cuts        every cut is within --tolerance of a beat (needs --beats), unless
              the shot declares "hit" (a time) or "cut_note" (a written choice);
              with --bars-only, cuts must be on downbeats
  framing     every shot has a framing and an action
  tiers       motion_tier is one of: still, parallax, motion, sung, graphic, footage
  windows     a sung take runs a whole number of seconds inside --sung-range and
              opens before its first word; a motion take is inside --motion-range
  plates      one plate is not the first frame of two takes, unless the later
              shot says "continues": "<shot id>". A motion shot without a start
              frame needs stillPlanned=false and a nonempty list of ingredients
  banned      no word of the board's "banned" list (or --banned) anywhere in a shot
  todo        no TODO, TBD, FIXME, XXX or "???" left in any text field
  lead share  seconds with "lead_on_screen": true, against "lead_share_target"
  budget      planned take seconds and take count against "budget"
  provenance  a real picture (archive, interview, photo-move) is never planned
              as a generated take (always checked); with --require-provenance,
              every shot says what it is (archive, interview, photo-move,
              generated-broll, reconstruction, graphic), every real row carries a
              "sourceId" from the sources log ("source" is read too), and every
              generated-broll or reconstruction row carries the "label" the
              viewer will see

Warnings (never fail): a shot under --min-shot seconds outside a declared run,
four shots in a row of one length, two shots in a row from one setup (same set
and framing), the same transition twice in a row, lead share above 85%, a real
picture planned as parallax (depth layers fill in pixels the picture never had).

The last line is the sentence for the board message: shots, lead share, takes,
planned seconds and, with --price-per-second, a list-price estimate of
planned seconds x price x --reroll-factor (2 by default: on the films this was
learned from, generated seconds ran about twice what the cut shows).

Examples:
  check_board.py 06-production/board.json
  check_board.py 06-production/board.json --beats 03-review/analysis/beats.json --price-per-second "$RATE"   # use a confirmed rate
  check_board.py 06-production/board.json --beats 03-review/analysis/beats.json --bars-only --require-provenance
  check_board.py 06-production/board.json --sung-range 4-15 --motion-range 4-12 --banned "brand,logo"

Paths follow film-project's folder standard (numbered-v1): the board is 06-production/board.json, the
beat map 03-review/analysis/beats.json. Run from the film root.

beats.json: {"beats": [seconds, ...], "downbeats": [seconds, ...]}

Exit status: 0 when every gate passes, 1 on any error, 2 on a file that
cannot be read. Standard library only.
"""
import argparse
import bisect
import json
import re
import sys

TIERS = ("still", "parallax", "motion", "sung", "graphic", "footage")
PAID = ("motion", "sung")
PROVENANCE = ("archive", "interview", "photo-move", "generated-broll", "reconstruction", "graphic")
TODO_RE = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b|\?\?\?")
TEXT_FIELDS = ("set", "action", "camera", "graphic", "transition_in", "prompt", "why", "label")


def rng(s):
    m = re.match(r"^(\d+)-(\d+)$", s)
    if not m or int(m.group(1)) > int(m.group(2)):
        raise argparse.ArgumentTypeError("write a range as LOW-HIGH, for example 4-15")
    return int(m.group(1)), int(m.group(2))


def nearest(sorted_times, t):
    i = bisect.bisect_left(sorted_times, t)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(sorted_times):
            d = abs(sorted_times[j] - t)
            if best is None or d < best:
                best = d
    return best


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board", help="the board file (JSON), 06-production/board.json")
    ap.add_argument("--beats", metavar="FILE", help="03-review/analysis/beats.json, with 'beats' and 'downbeats' in seconds")
    ap.add_argument("--bars-only", action="store_true", help="cuts must fall on downbeats (a film written on a bar map)")
    ap.add_argument("--tolerance", type=float, default=0.03, metavar="S",
                    help="how far a cut may sit from a beat, in seconds (default 0.03)")
    ap.add_argument("--sung-range", type=rng, default=(4, 15), metavar="LOW-HIGH",
                    help="whole seconds a sung or spoken take may run (default 4-15, Seedance 2.5 in November 2026: re-check)")
    ap.add_argument("--motion-range", type=rng, default=(3, 15), metavar="LOW-HIGH",
                    help="seconds a silent motion take may run (default 3-15: Flow Omni, 3-10 s without a paid plan, "
                         "checked 12 Dec 2026 in film-flow/references/flow-facts.md; set it to your model's limits)")
    ap.add_argument("--min-shot", type=float, default=1.0, metavar="S",
                    help="warn on a shot shorter than this outside a declared run (default 1.0)")
    ap.add_argument("--banned", default="", metavar="WORDS", help="comma-separated words added to the board's banned list")
    ap.add_argument("--price-per-second", type=float, metavar="X", help="list price of one generated second, for the estimate")
    ap.add_argument("--reroll-factor", type=float, default=2.0, metavar="K", help="generated over planned seconds (default 2)")
    ap.add_argument("--require-provenance", action="store_true", help="every shot must carry a provenance value (documentary)")
    args = ap.parse_args(argv)

    try:
        board = load(args.board)
        beats = load(args.beats) if args.beats else None
    except (OSError, ValueError) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2
    shots = board.get("shots") if isinstance(board, dict) else None
    if not isinstance(shots, list) or not shots:
        print('the board must be an object with a non-empty "shots" list', file=sys.stderr)
        return 2

    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    duration = board.get("duration")
    tol = args.tolerance
    banned = [w.strip().lower() for w in list(board.get("banned") or []) + args.banned.split(",") if w.strip()]

    grid = None
    if args.bars_only and not args.beats:
        ap.error("--bars-only requires --beats")
    if args.beats:
        if not isinstance(beats, dict):
            ap.error("--beats needs a JSON object")
        key = "downbeats" if args.bars_only else "beats"
        grid = sorted(float(t) for t in beats.get(key) or [])
        if not grid:
            print(f'{args.beats} has no "{key}" list', file=sys.stderr)
            return 2

    ids = set()
    for i, s in enumerate(shots):
        if not isinstance(s, dict):
            print(f"shot {i + 1} is not an object", file=sys.stderr)
            return 2
        sid = s.setdefault("id", f"shot {i + 1}")
        if not isinstance(sid, str):
            sid = s["id"] = str(sid)
        if sid in ids:
            err(f"{sid}: the id is used twice")
        ids.add(sid)
        if not isinstance(s.get("t0"), (int, float)) or not isinstance(s.get("t1"), (int, float)):
            print(f"{sid}: t0 and t1 must be numbers (seconds)", file=sys.stderr)
            return 2
        if s["t1"] <= s["t0"]:
            err(f"{sid}: ends at or before its start")

    # tile
    if abs(shots[0]["t0"]) > 1e-6:
        err(f"tile: the first shot starts at {shots[0]['t0']:.3f}, not 0")
    for a, b in zip(shots, shots[1:]):
        d = b["t0"] - a["t1"]
        if abs(d) > 1e-6:
            err(f"tile: {'a gap' if d > 0 else 'an overlap'} of {abs(d):.3f} s between {a['id']} and {b['id']}")
    if isinstance(duration, (int, float)):
        if abs(shots[-1]["t1"] - duration) > 1e-6:
            err(f"tile: the last shot ends at {shots[-1]['t1']:.3f}, the film at {duration:.3f}")
    else:
        warn('no "duration" in the board: the end of the last shot was not checked')
        duration = shots[-1]["t1"]

    lead_s = paid_s = 0.0
    n_takes = 0
    starts = {}
    prev = None
    same_len = 1
    for s in shots:
        sid = s["id"]
        length = s["t1"] - s["t0"]
        tier = s.get("motion_tier")

        # cuts
        if grid is not None and s["t0"] > 1e-6:
            d = nearest(grid, s["t0"])
            declared = s.get("cut_note") or (isinstance(s.get("hit"), (int, float)) and abs(s["hit"] - s["t0"]) <= tol)
            if d > tol and not declared:
                err(f"cuts: {sid} starts {d:.3f} s from the nearest {'downbeat' if args.bars_only else 'beat'} "
                    f"(move it, or write a cut_note saying why)")

        if not s.get("framing"):
            err(f"framing: {sid} has no framing")
        if not (s.get("action") or "").strip():
            err(f"framing: {sid} has no action")
        if tier not in TIERS:
            err(f"tiers: {sid} has motion_tier {tier!r}; use one of {', '.join(TIERS)}")

        # windows
        take = s.get("take_seconds")
        if tier in PAID:
            if not isinstance(take, (int, float)):
                err(f"windows: {sid} is a {tier} shot with no take_seconds")
            else:
                n_takes += 1
                paid_s += take
                lo, hi = args.sung_range if tier == "sung" else args.motion_range
                if not lo <= take <= hi:
                    err(f"windows: {sid} plans a {tier} take of {take} s, outside {lo}-{hi}")
                if tier == "sung":
                    if take != int(take):
                        err(f"windows: {sid} plans a sung take of {take} s; sung takes run whole seconds")
                    t_take, first = s.get("take_t0", s["t0"]), s.get("first_word")
                    if not isinstance(first, (int, float)):
                        err(f"windows: {sid} is sung but has no first_word time")
                    elif t_take >= first:
                        err(f"windows: {sid}'s take starts at {t_take:.3f}, not before its first word at {first:.3f}")
                    if not s.get("lines"):
                        err(f"windows: {sid} is sung but lists no lines")
                if take + 1e-6 < length:
                    warn(f"windows: {sid} shows {length:.2f} s but its take runs {take} s "
                         f"(a slowed take: say so in the action, and keep it off singing faces)")
        elif take:
            warn(f"{sid}: take_seconds on a {tier} shot is ignored")

        # plates
        plate = s.get("plate")
        if plate and tier in PAID:
            other = starts.get(plate)
            if other and s.get("continues") != other:
                err(f"plates: {sid} and {other} both start a take from plate {plate!r} "
                    f"(use another frame, or say \"continues\": \"{other}\")")
            starts.setdefault(plate, sid)
        if tier == "motion" and s.get("stillPlanned") is False:
            refs = s.get("ingredients")
            if plate or not isinstance(refs, list) or not refs or not all(isinstance(x, str) and x.strip() for x in refs):
                err(f"plates: {sid} needs ordered ingredients and no plate for an ingredients-only shot")
        elif tier in ("still", "parallax", "motion", "sung") and not plate:
            err(f"plates: {sid} is a {tier} shot with no plate")

        # banned, todo
        blob = " ".join(str(s.get(k) or "") for k in TEXT_FIELDS)
        low = blob.lower()
        for w in banned:
            if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low):
                err(f"banned: {sid} uses {w!r}")
        if TODO_RE.search(blob):
            err(f"todo: {sid} still has a placeholder")

        if args.require_provenance and s.get("provenance") not in PROVENANCE:
            err(f"provenance: {sid} has {s.get('provenance')!r}; use one of {', '.join(PROVENANCE)}")
        if s.get("provenance") in ("archive", "interview", "photo-move") and tier in PAID:
            err(f"provenance: {sid} is {s['provenance']} but plans a generated take; "
                f"a real picture shown as record is moved in code only")
        if s.get("provenance") in ("archive", "interview", "photo-move"):
            if not (s.get("sourceId") or s.get("source")):
                (err if args.require_provenance else warn)(
                    f"provenance: {sid} is {s['provenance']} with no sourceId (its id in the sources log)")
            if tier == "parallax":
                warn(f"provenance: {sid} is {s['provenance']} moved as parallax; depth layers invent hidden "
                     f"pixels, so a picture shown as record gets a plain code move (still)")
        if args.require_provenance and s.get("provenance") in ("generated-broll", "reconstruction") \
                and not (s.get("label") or "").strip():
            err(f"provenance: {sid} is {s['provenance']} with no label "
                f"(the words the viewer will see, for example \"Reconstruction · AI-generated\")")

        if s.get("lead_on_screen") is True:
            lead_s += length

        # warnings
        if length < args.min_shot and not s.get("run"):
            warn(f"pacing: {sid} is {length:.2f} s (under {args.min_shot:g} s and not marked as part of a run)")
        if prev is not None:
            pl = prev["t1"] - prev["t0"]
            same_len = same_len + 1 if abs(pl - length) < 0.02 else 1
            if same_len == 4:
                warn(f"pacing: four shots in a row of {length:.2f} s, ending at {sid}")
            if s.get("set") and s.get("set") == prev.get("set") and s.get("framing") == prev.get("framing") \
                    and s.get("continues") != prev["id"]:
                warn(f"setup: {prev['id']} and {sid} are the same set and framing in a row")
            tr = s.get("transition_in")
            if tr and tr != "cut" and tr == prev.get("transition_in"):
                warn(f"transition: {tr!r} twice in a row at {sid}")
        prev = s

    share = lead_s / duration if duration else 0.0
    target = board.get("lead_share_target")
    if isinstance(target, (int, float)):
        if share + 1e-9 < target:
            err(f"lead share: {share:.0%} on screen, the target is {target:.0%}")
        if share > 0.85:
            warn(f"lead share: {share:.0%}; above 85% leave room for inserts")

    budget = board.get("budget") or {}
    if isinstance(budget.get("take_seconds"), (int, float)) and paid_s > budget["take_seconds"] + 1e-6:
        err(f"budget: {paid_s:g} planned take seconds, the budget is {budget['take_seconds']:g}")
    if isinstance(budget.get("takes"), (int, float)) and n_takes > budget["takes"]:
        err(f"budget: {n_takes} takes, the budget is {budget['takes']}")

    for w in warnings:
        print(f"warning  {w}")
    for e in errors:
        print(f"ERROR    {e}")

    rate = len(shots) / (duration / 60.0) if duration else 0.0
    line = (f"{len(shots)} shots in {duration:.1f} s ({rate:.1f} a minute), lead on screen {share:.0%}, "
            f"{n_takes} takes ({paid_s:g} s planned")
    if args.price_per_second is not None:
        est = paid_s * args.price_per_second * args.reroll_factor
        line += f", about {est:.2f} at list with re-rolls x{args.reroll_factor:g}"
    line += f"); {len(warnings)} warnings, {len(errors)} errors"
    by_prov = {}
    for s in shots:
        if s.get("provenance"):
            by_prov[s["provenance"]] = by_prov.get(s["provenance"], 0.0) + s["t1"] - s["t0"]
    if by_prov and duration:
        print("provenance by screen time: " + ", ".join(
            f"{k} {v / duration:.0%}" for k, v in sorted(by_prov.items(), key=lambda kv: -kv[1])))
    print(line)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
