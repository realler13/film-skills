"""Inspect old still records offline. No generation, upload or polling.

  python3 -m claudia_kit frames list BOOK.json [IDS]
  python3 -m claudia_kit frames make BOOK.json [IDS] --max-usd N --dry-run
  python3 -m claudia_kit frames edit BOOK.json ID --from SRC --max-usd N --dry-run

These are November 2026 schemas and prices, unverified today. The director makes
new images from Flow cards. See film-director section 4.
"""
import argparse, json, re, struct, sys
from .common import Project, jload
from .run import RunError, ledger_rows, spent

MODEL = "openai/gpt-image-2.6-sunburst"
PRICE = {"low": 0.05, "medium": 0.09, "high": 0.128, "xhigh": 0.25, "max": 0.50, "auto": 0.25}   # US$ an image: Replicate's list, November 2026
ASPECTS = ("1:1 3:2 2:3 4:3 3:4 16:9 9:16 auto 1024x1024 1536x1024 1024x1536 1536x1152 1152x1536 2048x2048 2048x1152 "
           "1152x2048 3840x2160 2160x3840").split()            # the model's aspect_ratio values (its schema, November 2026)
LIVE, ENDED = {"submitted", "starting", "processing"}, {"failed", "canceled", "uncertain"}


def stills(P):
    S = P.book.get("stills") or {}
    if not isinstance(S, dict): sys.exit('the book\'s "stills" is {"<id>": {"prompt": "...", "images": [...]}, ...}')
    return S


def fill(P, text):
    """{subject}, {world} and {look:NAME} -> the book's own words, as they are."""
    def sub(m):
        k, _, arg = m.group(1).partition(":"); v = (P.book.get("looks") or {}).get(arg) if k == "look" else P.book.get(k)
        return v if v else sys.exit(f"a still's prompt names {m.group(0)}, but the book has no such {'look' if k == 'look' else k}")
    return re.sub(r"\{(subject|world|look:[^{}]+)\}", sub, text)


def out(P, sid): return P.dir / "frames" / f"{sid}.png"


def request(P, sid, st, quality=None, src=None):
    """-> (the model's input without the uploads, the images in order as the book names them)"""
    if not st.get("prompt"): sys.exit(f"still {sid}: no prompt")
    src = src or st.get("from"); imgs = ([src if re.search(r"\.(png|jpe?g|webp)$", src, re.I) else f"frames/{src}.png"] if src else []) + list(st.get("images") or [])
    aspect, q = st.get("aspect", P.book.get("defaults", {}).get("aspect_ratio", "16:9")), quality or st.get("quality", "high")
    if aspect not in ASPECTS: sys.exit(f"still {sid}: aspect {aspect!r} is not one the model takes: {' '.join(ASPECTS)}")
    if q not in PRICE: sys.exit(f"still {sid}: quality {q!r}: give low, medium, high, xhigh or max")
    return dict(prompt=fill(P, st["prompt"]), aspect_ratio=aspect, quality=q, output_format="png", background="opaque", number_of_images=1), imgs


def state(P, sid):
    """("made" | "flight" | "ended" | "new", its record)"""
    rec = jload(out(P, sid).with_suffix(".json"), {})
    if out(P, sid).exists(): return "made", rec
    if rec.get("status") in LIVE and rec.get("id"): return "flight", rec
    return ("ended" if rec.get("status") in ENDED else "new"), rec


def make(P, sid, st, cap, dry, planned=0.0, again=False, quality=None, src=None, made=(), timeout=600):
    """Validate a legacy request and return its historical estimated cost."""
    if not dry:
        raise RunError("frames is offline only. Use the director's Flow cards for new stills.")
    inp, imgs = request(P, sid, st, quality, src); c = PRICE[inp["quality"]]; kind, rec = state(P, sid)
    if kind == "flight" or (kind != "new" and not again):
        print(f"{sid}: {kind}, left unchanged")
        return 0.0
    for x in imgs:
        if not str(x).startswith("http") and not P.p(x).exists() and not (dry and x in made): raise RunError(f"{sid}: missing image {x}")
    total = spent(P) + planned
    if total + c > cap + 1e-9: raise RunError(f"{sid}: ${c:.2f} would take the ledger from ${total:.2f} past the cap of ${cap:.2f}; nothing sent")
    print(f"{sid}: November 2026 list for {MODEL}, USD {c:.3f}, offline only")
    print(json.dumps(dict(inp, input_images=imgs), indent=1, ensure_ascii=False))
    return c


def listing(P, ids):
    S = stills(P)
    for sid in ids:
        kind, rec = state(P, sid); f = out(P, sid); what = ""
        if kind == "made":
            b = f.read_bytes()[:24]; w, h = struct.unpack(">II", b[16:24]) if b[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)
            what = f"{w}x{h}" if w else "made"
        print(f"{sid:10s} {dict(made='made', flight='in flight', ended=rec.get('status', ''), new='not made')[kind]:10s} {what:10s} "
              f"{rec.get('quality', (S.get(sid) or {}).get('quality', 'high')):7s}" + (f" from {rec['from']}" if rec.get("from") else "")
              + (f"  {rec['id']}" if rec.get("id") else "") + ("" if sid in S else "  (not in the book's stills)"))
    rows = [r for r in ledger_rows(P) if r.get("kind") == "still"]
    print(f"stills in the ledger: ${sum(r['usd_est'] for r in rows):.2f} at list price over {len(rows)} submits (all: ${spent(P):.2f})")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="claudia_kit frames", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["make", "edit", "list"]); ap.add_argument("book"); ap.add_argument("ids", nargs="*")
    ap.add_argument("--from", dest="src", help="edit: the still (its id, or an image path) this one is an edit of; it goes up first")
    ap.add_argument("--max-usd", type=float, help="historical estimate limit for a dry run")
    ap.add_argument("--quality", choices=list(PRICE), help="historical quality override")
    ap.add_argument("--again", action="store_true", help="inspect an existing or failed job too")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--timeout", type=float, default=600, help="ignored; kept so older commands still parse")
    o = ap.parse_args(argv)
    if o.cmd != "list" and not o.dry_run:
        ap.error("frames is offline only. The director generates images in Flow.")
    P = Project(o.book)
    S = stills(P)
    if o.cmd == "list": return listing(P, o.ids or list(S))
    if o.cmd == "edit" and (len(o.ids) != 1 or not (o.src or (S.get(o.ids[0]) or {}).get("from"))):
        sys.exit("frames edit BOOK ID --from SRC: one still, and the still it is an edit of")
    if o.cmd == "make" and o.src: sys.exit("--from is for frames edit (or write \"from\" in the still)")
    ids = o.ids or list(S)
    for sid in ids:
        if sid not in S: sys.exit(f'no still {sid!r} in the book\'s "stills": add "{sid}": {{"prompt": "..."}}')
    if o.max_usd is None: sys.exit("give --max-usd: the most the ledger may reach after these stills")
    planned, n, made = 0.0, 0, set()
    try:
        for sid in ids:
            c = make(P, sid, S[sid], o.max_usd, o.dry_run, planned if o.dry_run else 0.0, o.again, o.quality,
                     o.src if o.cmd == "edit" else None, made, o.timeout)
            if c: planned += c; n += 1; made.add(f"frames/{sid}.png")
    except RunError as e:
        sys.exit(str(e))
    if o.dry_run: print(f"dry run: {n} still(s) within the cap, ${planned:.2f} at list price; nothing was sent")


if __name__ == "__main__":
    main()
