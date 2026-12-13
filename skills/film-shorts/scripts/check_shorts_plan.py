#!/usr/bin/env python3
"""check_shorts_plan: check a Shorts plan (templates/shorts.json.tmpl) before anything is rendered or posted.

  python3 check_shorts_plan.py                                   the plan of the film in the current folder
  python3 check_shorts_plan.py 14-shorts/shorts.json             exit 1 on any failure
  python3 check_shorts_plan.py 14-shorts/shorts.json --strict    missing texts and placeholders fail too
  python3 check_shorts_plan.py --root . --min 28 --max 34

Without a plan path it checks the plan named by project.json's "paths" map (key "shortsPlan") in --root (default
the current folder), else the folder standard's 14-shorts/shorts.json (film-project, references/layout.md). A
real Short's "edit" path is relative to the repository root (14-shorts/<id>.edit.json), as every path inside the
film's JSON is; a path that only resolves from the plan's own folder is still accepted.

Every Short has a "source", decided by the director: "film" (cut from the film; the default when the field is
missing), "generated" (new stills and takes made for the Short) or "real" (the director's own recording).

Shorts with source "film" or "generated" fail when
  - bed + sting is outside --min..--max seconds;
  - segments do not cover the bed exactly, in order, without a gap;
  - a cut between segments is off a bar line (film.bars.first + length x k) and its segment has no "reason";
  - a card is held under max(1.5 s, 1 s + 1 s per 12 characters), lies outside the Short, or crosses a cut;
  - (generated only) "shots" is missing: the shot ids whose take rows (film-motion) make its picture.
Shorts with source "real" skip the bar, bed and card-hold checks, and fail when
  - there are no ranges, or a range has in >= out (seconds of the recording; inline or in the file named by "edit");
  - "punchInMax" is missing or under 1.0, or a zoom key is above it;
  - a recording does not name its consent (the director's own consented footage only);
  - the summed length is outside the range agreed for its format ("lengthRange" on the Short or its edit file,
    or plan.formats[format].lengthRange); a Short with no agreed range fails. Never trim a thought to fit:
    agree a new range with the director instead.
YouTube and X limits checked 12 Dec 2026. The studio keeps titles below the platform limit.
Every Short fails when
  - "source" is not one of the three, or "horizontal" is present and not true or false;
  - the title is 100 characters or more;
  - a different cover is assigned or a segment uses a non-filling layout;
  - the X count estimate exceeds 280 (verify complex emoji and bare domains in the composer);
  - with --strict: missing opening or copy, invalid description, absent credit, main post link,
    thread hashtag or unresolved placeholder.
Film ranges are zero-based film frames, out exclusive. Standard library only.
"""
import argparse, json, os, re, sys, unicodedata

LINK = re.compile(r"https?://\S+|\[[^\]\n]*\]")
PLACEHOLDER = re.compile(r"\[[^\]\n]*\]|<[^>\n]+>|coming to this channel", re.I)
CREDIT = "Made with our open film skills: https://github.com/realler13/film-skills"
SOURCES = ("film", "generated", "real")


def xlen(text):
    t = LINK.sub("x" * 23, unicodedata.normalize("NFC", text))
    return sum(1 if (c <= 4351 or 8192 <= c <= 8205 or 8208 <= c <= 8223 or 8242 <= c <= 8247) else 2
               for c in map(ord, t))


def card_floor(text, fps):
    return max(1.5, 1.0 + len(text) / 12.0) * fps


def check_film(s, film, sting, lo, hi, fail):
    fps = film["fps"]
    bars = film.get("bars") or {}
    b0, b1 = s["bed"]
    if not 0 <= b0 < b1 <= film.get("frames", b1):
        fail("bed outside the film or empty")
    if s.get("end") != "sting":
        sting = 0
    elif sting <= 0:
        fail("missing sting length")
    frames = b1 - b0 + sting
    secs = frames / fps
    if not lo <= secs <= hi:
        fail(f"{secs:.2f} s, outside {lo} to {hi} s")
    segs = s.get("segments") or []
    if not segs:
        fail("segments missing")
    at = b0
    for g in segs:
        if g["out"] <= g["in"]:
            fail("empty or reversed segment")
        if g["in"] != at:
            fail(f"segment at {g['in']} does not follow {at}")
        if g["in"] != b0 and bars and (g["in"] - bars["first"]) % bars["length"] and not g.get("reason"):
            fail(f"cut at {g['in']} is off a bar line and has no reason")
        at = g["out"]
    if segs and at != b1:
        fail(f"segments end at {at}, the bed at {b1}")
    for c in s.get("cards") or []:
        need = card_floor(c["text"], fps)
        if c["out"] - c["in"] < need:
            fail(f"card '{c['text'][:30]}' held {c['out'] - c['in']} frames, needs {need:.0f}")
        if not (b0 <= c["in"] and c["out"] <= b1 + sting):
            fail(f"card '{c['text'][:30]}' lies outside the short")
        if segs and not any(g["in"] <= c["in"] and c["out"] <= g["out"] for g in segs) and c["in"] < b1:
            fail(f"card '{c['text'][:30]}' crosses a cut")
    if s.get("source") == "generated" and not s.get("shots"):
        fail("a generated Short names no shots (the take rows that make its picture, film-motion)")


def find_root(start):
    """The film's root: the nearest folder at or above start that holds project.json, else start."""
    d = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(d, "project.json")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return os.path.abspath(start)
        d = up


def layout_path(root, key, default):
    """A path of the folder standard (numbered-v1), overridden by project.json's "paths" map."""
    try:
        with open(os.path.join(root, "project.json"), encoding="utf-8") as f:
            paths = json.load(f).get("paths") or {}
    except (OSError, ValueError, AttributeError):
        paths = {}
    value = paths.get(key) if isinstance(paths, dict) else None
    return value if isinstance(value, str) and value else default


def check_real(s, plan, plan_dir, sting_secs, fail):
    edit = {}
    if s.get("edit"):
        path = os.path.join(find_root(plan_dir), s["edit"])          # repository-relative, the standard's rule
        if not os.path.exists(path) and os.path.exists(os.path.join(plan_dir, s["edit"])):
            path = os.path.join(plan_dir, s["edit"])                 # older plans: relative to the plan
        try:
            with open(path, encoding="utf-8") as f:
                edit = json.load(f)
        except (OSError, ValueError) as e:
            fail(f"edit file {s['edit']}: {e}")
    get = lambda k: edit[k] if k in edit else s.get(k)     # the edit file wins over copies in the plan
    ranges = get("ranges") or []
    if not ranges:
        fail("a real-footage Short has no ranges")
    for n, r in enumerate(ranges, 1):
        if not r.get("out", 0) > r.get("in", 0) >= 0:
            fail(f"range {n}: in {r.get('in')} and out {r.get('out')}")
    pmax = get("punchInMax")
    if not isinstance(pmax, (int, float)) or pmax < 1:
        fail("punchInMax missing or under 1.0: agree it with the director before the first cut")
    else:
        for n, r in enumerate(ranges, 1):
            for k in r.get("keys") or []:
                zs = [k.get("zoom", 1.0)] + ([k["h"]["zoom"]] if "zoom" in (k.get("h") or {}) else [])
                if max(zs) > pmax + 1e-9:
                    fail(f"range {n}: zoom {max(zs)} above punchInMax {pmax}")
    recs = get("recordings") or {}
    for n, r in enumerate(ranges, 1):
        if r.get("rec") not in recs:
            fail(f"range {n}: unknown recording")
    if not recs or not all(str(r.get("consent") or "").strip() for r in recs.values()):
        fail("a recording without written consent (the director's own consented footage only)")
    rng = get("lengthRange") or ((plan.get("formats") or {}).get(get("format") or "", {}) or {}).get("lengthRange")
    secs = sum(r.get("out", 0) - r.get("in", 0) for r in ranges) + (sting_secs if s.get("end") == "sting" else 0)
    if not rng:
        fail("no length range agreed for this format (lengthRange, or formats in the plan)")
    elif not rng[0] <= secs <= rng[1]:
        fail(f"{secs:.2f} s, outside the agreed {rng[0]} to {rng[1]} s: agree a new range, do not trim a thought")


def check(plan, lo, hi, strict, plan_dir="."):
    film = plan["film"]
    sting = (plan.get("sting") or {}).get("frames", 0)
    bad = []
    for s in plan.get("shorts", []):
        sid = f"short {s.get('n', '?')} ({s.get('id', '?')})"
        fail = lambda msg, sid=sid: bad.append(f"{sid}: {msg}")
        src = s.get("source", "film")
        if src not in SOURCES:
            fail(f"source '{src}' is not one of {', '.join(SOURCES)}")
        if "horizontal" in s and not isinstance(s["horizontal"], bool):
            fail("horizontal is not true or false")
        if s.get("cover", 0) != 0 or s.get("poster") or s.get("thumbnail"):
            fail("cover must be opening frame 0")
        try:
            for segment in [s, *(s.get("segments") or [])]:
                if segment.get("layout", "crop") not in ("crop", "stack", "full-height", "stacked", "boot"):
                    fail("use a full-height crop or a stacked pair for 9:16")
            if src == "real":
                check_real(s, plan, plan_dir, sting / film["fps"], fail)
            elif src in ("film", "generated"):
                check_film(s, film, sting, lo, hi, fail)
        except (AttributeError, KeyError, TypeError, ValueError, ZeroDivisionError, IndexError) as e:   # a plan not in this template's shape
            fail(f"a field is missing or of the wrong type ({type(e).__name__}: {e}); see templates/shorts.json.tmpl")
        title, desc = s.get("title") or "", s.get("description") or ""
        if len(title) >= 100:
            fail(f"title is {len(title)} characters")
        x = s.get("x") or {}
        posts = [x["post"]] if x.get("post") else []
        posts += x.get("replies") or []
        for i, p in enumerate(posts):
            if xlen(p) > 280:
                fail(f"X post {i + 1} counts {xlen(p)}")
        if strict:
            if not str(s.get("frame0") or "").strip():
                fail("describe the opening frame")
            if not plan.get("older_film") and CREDIT not in desc.splitlines():   # older films keep their wording
                fail("missing standalone film skills credit")
            if len(desc) > 5000 or re.search(r"[<>]", title + desc):
                fail("description over 5000 characters or angle brackets in YouTube copy")
            if re.search(r"https?://|www\.", x.get("post") or "", re.I):
                fail("link in the main X post")
            if any(re.search(r"(?<!\w)#\w", p) for p in posts):
                fail("hashtag in a Short's X thread")
            if not title.strip() or not desc.strip() or not (x.get("post") or "").strip():
                fail("a title, description or X post is missing")
            for name, text in [("title", title), ("description", desc)] + [(f"X post {i + 1}", p) for i, p in enumerate(posts)]:
                m = PLACEHOLDER.search(text)
                if m:
                    fail(f"{name} holds a placeholder: {m.group(0)}")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan", nargs="?",
                    help="the Shorts plan (default: project.json paths.shortsPlan in --root, else 14-shorts/shorts.json)")
    ap.add_argument("--root", default=".", help="the film's folder, used when no plan is given (default: .)")
    ap.add_argument("--min", type=float, default=28.0, help="shortest Short cut from the film, seconds (default 28)")
    ap.add_argument("--max", type=float, default=34.0, help="longest Short cut from the film, seconds (default 34)")
    ap.add_argument("--strict", action="store_true", help="missing texts and placeholders fail too")
    a = ap.parse_args()
    if not a.plan:
        root = find_root(a.root)
        a.plan = os.path.join(root, layout_path(root, "shortsPlan", "14-shorts/shorts.json"))
        if not os.path.isfile(a.plan):
            ap.error(f"no plan at {a.plan}: give its path, or start it from templates/shorts.json.tmpl")
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    bad = check(plan, a.min, a.max, a.strict, os.path.dirname(os.path.abspath(a.plan)))
    for b in bad:
        print("FAIL", b)
    by = {}
    for s in plan.get("shorts", []):
        by[s.get("source", "film")] = by.get(s.get("source", "film"), 0) + 1
    kinds = ", ".join(f"{n} {k}" for k, n in sorted(by.items()))
    print(f"{len(plan.get('shorts', []))} shorts ({kinds}), {len(bad)} failures")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
