#!/usr/bin/env python3
"""Read an edited cut-editor composition back into an EDL JSON in the base EDL's schema.

  python3 remotion_to_edl.py src/pieces/cut-editor/edits/rough-v18.tsx
      -> 11-cut/rough-v18-edit-NN.json (the first free NN; never overwrites)
  options: --out PATH, --fill-black (fill gaps with black segments), --allow-invalid (write despite gaps/overlaps)

Every <Sequence key="seg-NNN" ...> in the edit is matched to segment NNN of the base EDL named in the file's
`// base-edl:` header. Timing comes back as (Remotion 4.0.545: durationInFrames and trimBefore count child-clock
frames):
  inFrame  = from
  outFrame = from + durationInFrames / playbackRate
  srcIn    = trimBefore / fps        (the base value kept, digit for digit, when unchanged)
  speed    = playbackRate
Every other field (shot, source, role, note, raw, segment, thumb, ...) is the base segment's. Checks: the segments
tile 0..masterFrames with no gap or overlap, every srcIn + frames * speed / fps fits inside its source (ffprobe),
and the film still ends on the master's last frame. Nothing is written when the tiling fails, unless asked.
"""
import argparse
import re
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edl_roundtrip as er  # noqa: E402
from edl_roundtrip import finish_import, load_edl, make_segment, add_root_arg, set_root  # noqa: E402

ATTR = re.compile(r'([A-Za-z_][\w]*)\s*=\s*(?:"((?:[^"\\]|\\.)*)"|\{\s*([^{}]*?)\s*\})|([A-Za-z_][\w]*)(?=[\s/>])')


def parse_tags(text):
    """Every <Sequence ...> opening tag in the <Track> as a dict of its literal attributes."""
    start = text.find("<Track")
    end = text.find("</Track>")
    body = text[start:end] if start >= 0 and end > start else text
    tags = []
    for m in re.finditer(r"<Sequence\b(.*?)>", body, re.S):
        attrs = {}
        for a in ATTR.finditer(m.group(1)):
            if a.group(4):
                attrs[a.group(4)] = True
            elif a.group(2) is not None:
                attrs[a.group(1)] = a.group(2)
            else:
                attrs[a.group(1)] = a.group(3)
        line = body[:m.start()].count("\n") + text[:max(start, 0)].count("\n") + 1
        attrs["_line"] = line
        tags.append(attrs)
    return tags


def number(attrs, key, default):
    v = attrs.get(key)
    if v is None:
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        raise SystemExit(f"line {attrs['_line']}: {key}={{{v}}} is not a literal number")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit", help="src/pieces/cut-editor/edits/<name>.tsx")
    ap.add_argument("--base", help="base EDL (default: the file's // base-edl: header)")
    ap.add_argument("--out", help="output path (default 11-cut/<base>-edit-NN.json)")
    ap.add_argument("--fill-black", action="store_true", help="fill gaps with black segments")
    ap.add_argument("--allow-invalid", action="store_true", help="write even if the segments do not tile")
    add_root_arg(ap)
    args = ap.parse_args()
    set_root(args.root)
    text = Path(args.edit).read_text(encoding="utf-8")
    base_path = args.base
    if not base_path:
        m = re.search(r"^// base-edl: (\S+)", text, re.M)
        if not m:
            sys.exit("no // base-edl: header; pass --base")
        base_path = er.REPO / m.group(1)
    base = load_edl(base_path)
    fps = float(base["fps"])
    report = []
    segs, seen = [], {}
    for t in parse_tags(text):
        key = t.get("key", "")
        m = re.fullmatch(r"seg-(\d+)", key)
        if not m or not (1 <= int(m.group(1)) <= len(base["segments"])):
            sys.exit(f"line {t['_line']}: <Sequence> without a known key (seg-NNN): {key!r}")
        idx = int(m.group(1)) - 1
        b = base["segments"][idx]
        if key in seen:
            report.append(f"NOTE {key} ({b['shot']}) appears twice (split or duplicated in Studio): both kept, same "
                          "fields")
        seen[key] = True
        if t.get("hidden") in (True, "true"):
            report.append(f"NOTE {key} ({b['shot']}) is hidden in Studio: left out (its frames become a gap)")
            continue
        rate = number(t, "playbackRate", 1.0)
        dur_child = number(t, "durationInFrames", None)
        if dur_child is None:
            sys.exit(f"line {t['_line']}: {key} has no durationInFrames")
        frm = number(t, "from", 0.0)
        frames = dur_child / rate
        if abs(frames - round(frames)) > 1e-3 or abs(frm - round(frm)) > 1e-6:
            report.append(f"NOTE {key} ({b['shot']}): from {frm} / {frames:.4f} visible frames not whole; rounded")
        in_f = int(round(frm))
        out_f = in_f + int(round(frames))
        src_in = number(t, "trimBefore", 0.0) / fps
        segs.append(make_segment(b, in_f, out_f, src_in, rate))
    missing = [f"seg-{i + 1:03d}" for i in range(len(base["segments"])) if f"seg-{i + 1:03d}" not in seen]
    for k in missing:
        report.append(f"NOTE {k} ({base['segments'][int(k[4:]) - 1]['shot']}) was deleted in Studio")
    sys.exit(finish_import(base, base_path, segs, args.out, "remotion studio (" + str(Path(args.edit).name) + ")",
                           args.fill_black, args.allow_invalid, report))


if __name__ == "__main__":
    main()
