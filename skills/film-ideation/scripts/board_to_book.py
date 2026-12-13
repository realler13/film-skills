#!/usr/bin/env python3
"""board_to_book: turn a storyboard (board.json, this skill's shape) into the data file that
film-books' build_book.py reads, so the board can be shown as an HTML page with a note box per shot.

  python3 board_to_book.py 06-production/board.json --fps 24 [--stills DIR] [--lines lines.json] [--out 06-production/board-book.json]
  Use the card data in a film-books pagekit page (see references/storyboard.md, section 10).

Paths follow film-project's folder standard (numbered-v1): the board is 06-production/board.json, its card data
06-production/board-book.json (the default, beside the board) and the page 06-production/pages/board.html.

The board keeps times in seconds and its own field names (t0, t1, camera, motion_tier, take_seconds, plate);
film-books keeps frames and card names (film, moves, video.seconds, frame). This script only renames and converts.
It changes nothing in board.json; run it again whenever the board changes.

What goes where
  t0, t1 (seconds)        film: [round(t0*fps), round(t1*fps)]
  set (or section)        title
  framing, action, graphic, label, provenance, why   the same names
  camera                  moves
  notes                   note
  lines                   line: the line numbers, or their text when --lines gives a table
  motion_tier sung        sung: true
  motion_tier motion/sung video.seconds = take_seconds (the take length; with no prompt yet the page lists the shot as
                          still to make, not as a take to generate)
  plate                   frame: the picture DIR/<plate>.<png|jpg|jpeg|webp>, when --stills is given
  budget.take_seconds     budget.total, unit "s"
  lead_on_screen          the page's summary line: the lead's share of screen time against the target

--lines is a JSON list (or an object with "lines") whose items have a number ("n", "line" or "id") and "text";
a plain list of strings is numbered from 1.

Standard library only. Exit 0 written, 2 bad input.
"""
import argparse, json, os, sys, tempfile


def fail(msg):
    print(f"board_to_book: {msg}", file=sys.stderr)
    sys.exit(2)


def load_lines(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, dict):
        d = d.get("lines", [])
    out = {}
    for i, row in enumerate(d, 1):
        if isinstance(row, str):
            out[i] = row
        elif isinstance(row, dict):
            n = row.get("n", row.get("line", row.get("id", i)))
            out[n] = str(row.get("text", ""))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board", help="06-production/board.json (shape: templates/board.json.tmpl)")
    ap.add_argument("--fps", type=float, required=True, help="frames per second of the film clock")
    ap.add_argument("--stills", help="folder of pictures named <plate>.png (or .jpg, .jpeg, .webp)")
    ap.add_argument("--lines", help="a JSON table of the sung or spoken lines, to show their text")
    ap.add_argument("--out", help="where to write (default: board-book.json beside the board, 06-production/board-book.json)")
    ap.add_argument("--question", help="the one question the page asks the director")
    a = ap.parse_args()

    try:
        with open(a.board, encoding="utf-8") as f:
            board = json.load(f)
    except (OSError, ValueError) as e:
        fail(f"cannot read {a.board}: {e}")
    if a.fps <= 0:
        fail("--fps must be positive")
    shots = board.get("shots")
    if not isinstance(shots, list) or not shots:
        fail("the board has no shots")
    lines = load_lines(a.lines) if a.lines else {}
    out_path = a.out or os.path.join(os.path.dirname(os.path.abspath(a.board)), "board-book.json")
    base = os.path.dirname(os.path.abspath(out_path))

    cards, lead, total = [], 0.0, 0.0
    for i, s in enumerate(shots, 1):
        if not isinstance(s, dict):
            fail(f"shot {i} is not an object")
        sid = str(s.get("id") or f"s{i:03d}")
        t0, t1 = s.get("t0"), s.get("t1")
        if not all(isinstance(t, (int, float)) for t in (t0, t1)) or t1 <= t0:
            fail(f"{sid}: t0 and t1 must be numbers with t1 after t0")
        total += t1 - t0
        if s.get("lead_on_screen"):
            lead += t1 - t0
        c = {"id": sid, "title": str(s.get("set") or s.get("section") or sid),
             "film": [round(t0 * a.fps), round(t1 * a.fps)]}
        for k in ("framing", "action", "graphic", "label", "provenance", "why"):
            if s.get(k):
                c[k] = s[k]
        if s.get("camera"):
            c["moves"] = s["camera"]
        if s.get("notes"):
            c["note"] = s["notes"]
        nums = s.get("lines") or []
        if nums:
            c["line"] = " / ".join(lines.get(n, f"line {n}") for n in nums)
        tier = s.get("motion_tier")
        if tier == "sung":
            c["sung"] = True
        if tier in ("motion", "sung") and isinstance(s.get("take_seconds"), (int, float)):
            c["video"] = {"seconds": s["take_seconds"]}
        if tier == "motion" and s.get("stillPlanned") is False:
            items = s.get("ingredients")
            if s.get("plate") or not isinstance(items, list) or not items or not all(
                    isinstance(item, str) and item.strip() for item in items):
                fail(f"{sid}: a motion shot without a start needs ordered ingredients and no plate")
            c["note"] = " · ".join(filter(None, [c.get("note"), "Ingredients only: " + ", ".join(items)]))
        if a.stills and s.get("plate"):
            for ext in ("png", "jpg", "jpeg", "webp"):
                p = os.path.join(a.stills, f"{s['plate']}.{ext}")
                if os.path.isfile(p):
                    c["frame"] = os.path.relpath(p, base)
                    break
        cards.append(c)

    book = {"title": f"{board.get('title', 'Film')}: the board", "fps": a.fps, "shots": cards}
    if board.get("device"):
        book["lead"] = f"The device: {board['device']}"
    if a.question:
        book["question"] = a.question
    summary = []
    if total:
        share = f"lead on screen {100 * lead / total:.0f} %"
        tgt = board.get("lead_share_target")
        if isinstance(tgt, (int, float)):
            share += f" (target {100 * tgt:.0f} %)"
        summary.append(share)
    if summary:
        book["summary"] = " · ".join(summary)
    b = board.get("budget") or {}
    if isinstance(b.get("take_seconds"), (int, float)):
        book["budget"] = {"total": b["take_seconds"], "unit": "s", "label": "Take seconds planned"}

    fd, tmp = tempfile.mkstemp(dir=base, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(book, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tmp, 0o644)
    os.replace(tmp, out_path)
    print(f"board_to_book: {len(cards)} shots -> {out_path}")


if __name__ == "__main__":
    main()
