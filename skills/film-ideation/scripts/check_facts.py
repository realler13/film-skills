#!/usr/bin/env python3
"""Check the facts file behind a film's on-screen copy.

Every real-world statement a viewer can read (a ticker line, a headline, a date
slug, a statistic, a quote) has one row in a facts file, with the page it was
checked against beside it. This script fails when a row that is on screen is
not verified, has no source, or has no check date, and it lists rows whose
check is older than N days so they can be read again before an export.

The facts file is JSON (see templates/facts.json.tmpl), one per topic in
05-research/facts/<topic>.json (film-project's folder standard, numbered-v1):

  {"facts":   [{"id": "f01", "text": "...", "date": "1980-03",
                "says": "...", "sources": ["https://..."],
                "checked": "2026-11-22", "verdict": "verified",
                "confidence": "high", "on_screen": true,
                "switch": "", "kept_off": "", "note": ""}],
   "dropped": [{"candidate": "...", "reason": "..."}]}

verdict is one of: verified, unverified, wrong, dropped.
Only a verified row may have "on_screen": true.

Examples:
  check_facts.py 05-research/facts/ticker.json
  check_facts.py 05-research/facts/ticker.json --max-age 30 --fail-stale
  check_facts.py 05-research/facts/ticker.json --copy src/vfx/data/ticker.json --copy src/vfx/data/cards.json
  check_facts.py 05-research/facts/ticker.json --today 2026-12-24 --max-age 30

Exit status: 0 when every gate passes, 1 on any error, 2 on a file that
cannot be read. Standard library only.
"""
import argparse
import datetime as dt
import json
import re
import sys

VERDICTS = ("verified", "unverified", "wrong", "dropped")
CONFIDENCE = ("high", "medium", "low")
DATE_RE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def parse_day(s):
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def strings(x):
    """Every string inside a decoded JSON value."""
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("facts", help="the facts file (JSON), 05-research/facts/<topic>.json")
    ap.add_argument("--max-age", type=int, default=30, metavar="N",
                    help="list on-screen rows checked more than N days ago (default 30; 0 turns it off)")
    ap.add_argument("--fail-stale", action="store_true",
                    help="exit 1 when any on-screen row is older than --max-age")
    ap.add_argument("--today", metavar="YYYY-MM-DD",
                    help="the day to measure ages from (default: today)")
    ap.add_argument("--copy", action="append", default=[], metavar="FILE",
                    help="a text or JSON file holding the copy that is drawn; each on-screen "
                         "row's text must occur in at least one (repeatable)")
    ap.add_argument("--allow-low", action="store_true",
                    help="let a row with confidence 'low' or 'medium' stay on screen (a warning, not an error)")
    args = ap.parse_args(argv)

    try:
        with open(args.facts, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        print(f"cannot read {args.facts}: {e}", file=sys.stderr)
        return 2
    if not isinstance(data, dict) or not isinstance(data.get("facts"), list):
        print('the facts file must be an object with a "facts" list', file=sys.stderr)
        return 2

    today = parse_day(args.today) if args.today else dt.date.today()
    if today is None:
        print("--today must be YYYY-MM-DD", file=sys.stderr)
        return 2

    copy_text = []
    for path in args.copy:
        try:
            with open(path, encoding="utf-8") as f:
                body = f.read()
            try:  # a JSON file escapes quotes, so match against its decoded strings too
                body += "\n" + "\n".join(strings(json.loads(body)))
            except ValueError:
                pass
            copy_text.append((path, body))
        except OSError as e:
            print(f"cannot read {path}: {e}", file=sys.stderr)
            return 2

    errors, warnings, stale = [], [], []
    seen_ids, seen_text = set(), set()
    n_on = 0

    for i, row in enumerate(data["facts"]):
        if not isinstance(row, dict):
            errors.append(f"row {i}: not an object")
            continue
        rid = str(row.get("id") or f"row {i}")
        text = row.get("text")
        verdict = row.get("verdict")
        on = row.get("on_screen", False)
        sources = row.get("sources") or []

        if rid in seen_ids:
            errors.append(f"{rid}: the id is used twice")
        seen_ids.add(rid)
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{rid}: no text")
            text = ""
        elif text in seen_text:
            warnings.append(f"{rid}: the same text as another row: {text!r}")
        seen_text.add(text)
        if verdict not in VERDICTS:
            errors.append(f"{rid}: verdict is {verdict!r}; use one of {', '.join(VERDICTS)}")
        if not isinstance(on, bool):
            errors.append(f"{rid}: on_screen must be true or false")
            on = bool(on)
        if not isinstance(sources, list) or any(not isinstance(s, str) for s in sources):
            errors.append(f"{rid}: sources must be a list of strings")
            sources = []
        bad = [s for s in sources if not re.match(r"^https?://\S+$", s)]
        if bad:
            warnings.append(f"{rid}: a source that is not a URL (fine for a book or a document "
                            f"held on file, as long as someone can find it): {bad[0]!r}")
        date = row.get("date")
        if date not in (None, "") and not (isinstance(date, str) and DATE_RE.match(date)):
            errors.append(f"{rid}: date is {date!r}; write YYYY, YYYY-MM or YYYY-MM-DD")
        conf = row.get("confidence")
        if conf not in (None, "") and conf not in CONFIDENCE:
            errors.append(f"{rid}: confidence is {conf!r}; use one of {', '.join(CONFIDENCE)}")

        checked = parse_day(row.get("checked")) if row.get("checked") else None
        if row.get("checked") and checked is None:
            errors.append(f"{rid}: checked is {row.get('checked')!r}; write YYYY-MM-DD")
        if checked and checked > today:
            errors.append(f"{rid}: checked on {checked}, which is after {today}")

        if verdict == "verified":
            if not sources:
                errors.append(f"{rid}: verified, but no source")
            if not checked and not (row.get("checked")):
                errors.append(f"{rid}: verified, but no check date")
            if not (row.get("says") or "").strip():
                warnings.append(f"{rid}: no 'says' (the words of the source that carry the fact)")
        elif verdict in ("unverified", "wrong", "dropped"):
            if not (row.get("note") or row.get("kept_off") or "").strip():
                warnings.append(f"{rid}: {verdict}, with no note saying why")

        if on:
            n_on += 1
            if verdict != "verified":
                errors.append(f"{rid}: on screen with verdict {verdict!r}: {text!r}")
            if conf in ("low", "medium"):   # screen-copy.md: a secondary-only fact stays off screen
                (warnings if args.allow_low else errors).append(
                    f"{rid}: on screen with {conf} confidence: {text!r}")
            if checked and args.max_age > 0:
                age = (today - checked).days
                if age > args.max_age:
                    stale.append((age, rid, text, row.get("checked")))
            if copy_text and text and not any(text in body for _, body in copy_text):
                errors.append(f"{rid}: on screen, but its text is in none of the copy files: {text!r}")

    dropped = data.get("dropped", [])
    if not isinstance(dropped, list):
        errors.append('"dropped" must be a list')
        dropped = []
    for i, d in enumerate(dropped):
        if not isinstance(d, dict) or not (d.get("candidate") or "").strip():
            errors.append(f"dropped {i}: no candidate")
        elif not (d.get("reason") or "").strip():
            errors.append(f"dropped {i}: no reason for {d['candidate']!r}")

    for w in warnings:
        print(f"warning  {w}")
    for age, rid, text, day in sorted(stale, reverse=True):
        print(f"stale    {rid}: checked {day}, {age} days ago: {text!r}")
    for e in errors:
        print(f"ERROR    {e}")

    total = len(data["facts"])
    print(f"facts {total}, on screen {n_on}, dropped {len(dropped)}, "
          f"stale {len(stale)}, warnings {len(warnings)}, errors {len(errors)}")
    if errors or (stale and args.fail_stale):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
