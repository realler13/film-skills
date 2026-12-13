#!/usr/bin/env python3
"""flatten_vtt: WebVTT with overlapping cues to WebVTT with none, for an MP4 caption track.

  python3 flatten_vtt.py IN.vtt OUT.vtt
  python3 flatten_vtt.py --check IN.vtt OUT.vtt   # compare the active text without writing

Layout (film-project, references/layout.md): IN is src/vfx/data/film.en.vtt, OUT goes to
11-cut/out/ (for example 11-cut/out/<slug>-cut-vNN-flat.en.vtt) for the MP4 track only.

Why: the MP4 text track (mov_text) shows one cue at a time and cuts an overlapped cue short. When a sung line runs
under a line of speech, or a [Source: ...] cue runs over both, mux a flattened file and ship the original as the
sidecar: two files from one source.

How: the timeline is split at every cue boundary; each piece shows the text of every cue active in it, in order of
start time, one cue per line; neighbouring pieces with the same text are joined. Cue settings and identifiers are
dropped (mov_text ignores them); NOTE, STYLE and REGION blocks are skipped.

OUT is written beside its final name and renamed into place; an existing OUT is replaced. It refuses IN = OUT.
Prints "N cues -> M non-overlapping". Standard library only. Adapted from the tool film 3 was exported with.
"""
import os, re, sys

STAMP = re.compile(r"((?:\d+:)?\d+:\d+\.\d+)\s+-->\s+((?:\d+:)?\d+:\d+\.\d+)")


def t2s(t):
    h, m, s = (["0"] + t.split(":"))[-3:]
    return int(h) * 3600 + int(m) * 60 + float(s)


def s2t(x):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def read_cues(text):
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = block.strip().splitlines()
        if not lines or lines[0].split(maxsplit=1)[0] in ("NOTE", "STYLE", "REGION", "WEBVTT"):
            continue
        for i, l in enumerate(lines):
            m = STAMP.match(l)
            if m:
                body = "\n".join(lines[i + 1:]).strip()
                a, b = t2s(m.group(1)), t2s(m.group(2))
                if b <= a or not body or i > 1 or "-->" in body:
                    raise ValueError(f"invalid cue at {l!r}")
                cues.append((a, b, body))
                break
        else:
            raise ValueError(f"missing cue timing at {lines[0]!r}")
    return cues


def flatten(cues):
    edges = sorted({t for c in cues for t in c[:2]})
    by_start = sorted(cues, key=lambda c: c[0])
    out = []
    for a, b in zip(edges, edges[1:]):
        text = "\n".join(c[2] for c in by_start if c[0] <= a and c[1] >= b)
        if not text:
            continue
        if out and out[-1][2] == text and abs(out[-1][1] - a) < 1e-6:
            out[-1][1] = b
        else:
            out.append([a, b, text])
    return out


def check_flat(cues, flat):
    if any(left[1] > right[0] for left, right in zip(flat, flat[1:])):
        raise ValueError("flat cues overlap or are out of order")
    # Compare the actual files across both sets of boundaries, including silent gaps.
    edges = sorted({t for cue in cues + flat for t in cue[:2]})
    ordered = sorted(cues, key=lambda c: c[0])
    for t in edges:
        expected = "\n".join(text for start, end, text in ordered if start <= t < end)
        actual = next((text for start, end, text in flat if start <= t < end), "")
        if expected != actual:
            raise ValueError(f"active text differs at {s2t(t)}")


def main(argv):
    check = argv[1:2] == ["--check"]
    if check:
        argv = [argv[0], *argv[2:]]
    if len(argv) != 3 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) > 1 and argv[1] in ("-h", "--help") else 2
    src, dst = argv[1], argv[2]
    if os.path.abspath(src) == os.path.abspath(dst):
        print("flatten_vtt: IN and OUT are the same file; the sidecar must keep the original", file=sys.stderr)
        return 2
    with open(src, encoding="utf-8-sig") as f:
        cues = read_cues(f.read())
    if not cues:
        print(f"flatten_vtt: no cues found in {src}", file=sys.stderr)
        return 1
    if check:
        with open(dst, encoding="utf-8-sig") as f:
            check_flat(cues, read_cues(f.read()))
        print(f"{dst}: no overlap, active text matches")
        return 0
    flat = flatten(cues)
    lines = ["WEBVTT", ""]
    for a, b, text in flat:
        lines += [f"{s2t(a)} --> {s2t(b)}", text, ""]
    tmp = dst + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.replace(tmp, dst)
    print(f"{dst}: {len(cues)} cues -> {len(flat)} non-overlapping")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except (OSError, ValueError) as exc:
        sys.exit(f"flatten_vtt: {exc}")
