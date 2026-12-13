#!/usr/bin/env python3
"""punch_in: the ffmpeg commands for a real-footage Short, 9:16 and 16:9, from one edit file of ranges and zoom keys.

  python3 punch_in.py 14-shorts/ID.edit.json                     dry run (the default): check, print both commands
  python3 punch_in.py 14-shorts/ID.edit.json --write 14-shorts/out/commands
                                                                 also write <id>-9x16.sh and <id>-16x9.sh (new files only)
  python3 punch_in.py 14-shorts/ID.edit.json --only vertical     one aspect

Run it, and the commands it writes, from the film's root: the paths in the edit file are relative to the
repository root (film-project's folder standard, references/layout.md). The edit file is
templates/real-short.json.tmpl filled in, kept as 14-shorts/<id>.edit.json; the recordings sit in 14-shorts/media/
and the outputs go to 14-shorts/out/<slug>-short-NN-<name>-9x16-vNN.mp4 (and -16x9-vNN.mp4). Write the command
scripts into an out/ folder (14-shorts/out/commands/) or a scratch folder outside the repository, never elsewhere
in a numbered folder: the layout keeps runnable files out of stage folders. In short:
  recordings  {id: {"file", "width", "height", "fps", "consent"}}: the director's own consented recordings,
              read only; the commands write new files and never touch them (ffmpeg -n refuses to overwrite)
  punchInMax  the tightest zoom the director agreed before the first cut (1.0 = the widest crop of that aspect)
  ranges      in play order: {"rec", "in", "out", "keys": [{"at", "zoom", "cx", "cy", "h": {...}}]}
              in/out are seconds of the recording (cut points from cut_on_silence.py); a key holds from "at"
              (seconds into the range) until the next key: a punch-in is a cut, not a slow zoom. cx, cy are the
              crop centre as fractions of the recording's width and height. "h" overrides zoom/cx/cy for the
              16:9 version only.
  fade        seconds of audio fade at each range's edges (default 0.01)
  outputs     {"vertical": {"w": 1080, "h": 1920, "file"}, "horizontal": {"w": 1920, "h": 1080, "file"}}

Zoom 1.0 is the largest crop of the output's shape that fits the recording (for 9:16 from 3840x2160: 1215x2160).
It refuses (exit 1):
  - a zoom above punchInMax or below 1.0, a key outside its range, ranges with in >= out, an unknown recording,
    a recording without "consent";
It warns:
  - when a crop is smaller than the output, so the picture would be upscaled (from 3840x2160 a 9:16 Short at
    1080x1920 has room for zoom 1.125; from 1920x1080 even zoom 1.0 is upscaled 1.78 times).
Times are rounded to frames of each recording's fps. Video pieces are cut per key, audio per range, so a punch-in
never puts a fade inside a sentence. It writes commands, it does not run them. Standard library.
"""
import argparse, json, os, shlex, sys

ASPECTS = {"vertical": (1080, 1920), "horizontal": (1920, 1080)}


def even(x):
    return max(2, int(x) // 2 * 2)


def crop_box(rw, rh, ow, oh, zoom, cx, cy):
    """Largest crop of the output's shape inside the recording, divided by zoom, centred at (cx, cy), clamped."""
    if rw / rh > ow / oh:
        h = rh / zoom
        w = h * ow / oh
    else:
        w = rw / zoom
        h = w * oh / ow
    w, h = even(w), even(h)
    x = min(max(cx * rw - w / 2, 0), rw - w)
    y = min(max(cy * rh - h / 2, 0), rh - h)
    return w, h, int(x), int(y)


def build(edit, aspect, problems, warnings):
    ow, oh = (edit.get("outputs", {}).get(aspect, {}).get(k) for k in ("w", "h"))
    ow, oh = ow or ASPECTS[aspect][0], oh or ASPECTS[aspect][1]
    recs = edit["recordings"]
    order = []
    for r in edit["ranges"]:
        rid = r.get("rec") or next(iter(recs))
        if rid not in order:
            order.append(rid)
    idx = {rid: i for i, rid in enumerate(order)}
    fade = float(edit.get("fade", 0.01))
    vparts, aparts, graph = [], [], []
    for n, r in enumerate(edit["ranges"]):
        rid = r.get("rec") or next(iter(recs))
        rec = recs[rid]
        fps = float(rec.get("fps", 30))
        f_in, f_out = round(r["in"] * fps), round(r["out"] * fps)
        keys = sorted(r.get("keys") or [{"at": 0, "zoom": 1.0, "cx": 0.5, "cy": 0.5}], key=lambda k: k["at"])
        if keys[0]["at"] > 0:
            keys = [dict(keys[0], at=0)] + keys
        bounds = [f_in + round(k["at"] * fps) for k in keys] + [f_out]
        for j, k in enumerate(keys):
            a, b = bounds[j], bounds[j + 1]
            if b <= a:
                continue
            kk = dict(k, **(k.get("h") or {})) if aspect == "horizontal" else k
            z, cx, cy = float(kk.get("zoom", 1.0)), float(kk.get("cx", 0.5)), float(kk.get("cy", 0.5))
            w, h, x, y = crop_box(rec["width"], rec["height"], ow, oh, z, cx, cy)
            if w < ow - 1:
                warnings.append(f"{aspect}: range {n + 1} key {j + 1}: crop {w}x{h} is upscaled to {ow}x{oh}")
            lab = f"v{n}_{j}"
            graph.append(f"[{idx[rid]}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,"
                         f"crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos,setsar=1,fps={fps:g}[{lab}]")
            vparts.append(f"[{lab}]")
        dur = (f_out - f_in) / fps
        lab = f"a{n}"
        fd = min(fade, dur / 4)
        graph.append(f"[{idx[rid]}:a]atrim=start={f_in / fps:.6f}:end={f_out / fps:.6f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={fd:.3f},afade=t=out:st={dur - fd:.6f}:d={fd:.3f}[{lab}]")
        aparts.append(f"[{lab}]")
    graph.append("".join(vparts) + f"concat=n={len(vparts)}:v=1:a=0[v]")
    graph.append("".join(aparts) + f"concat=n={len(aparts)}:v=0:a=1[a]")
    out = edit.get("outputs", {}).get(aspect, {}).get("file")
    if not out:
        out = f"14-shorts/out/{edit.get('id', 'short')}-{'9x16' if aspect == 'vertical' else '16x9'}-v01.mp4"
        warnings.append(f"outputs.{aspect}.file is not set: using {out}; the standard name is "
                        f"14-shorts/out/<slug>-short-NN-<name>-{'9x16' if aspect == 'vertical' else '16x9'}-vNN.mp4")
    cmd = ["ffmpeg", "-n"]
    for rid in order:
        cmd += ["-i", recs[rid]["file"]]
    cmd += ["-filter_complex", ";\n".join(graph), "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out]
    return cmd, out


def check(edit, problems):
    recs = edit.get("recordings") or {}
    if not recs:
        problems.append("no recordings")
    for rid, rec in recs.items():
        if not str(rec.get("consent") or "").strip():
            problems.append(f"recording {rid}: no consent recorded (the director's own consented footage only)")
        for k in ("file", "width", "height"):
            if not rec.get(k):
                problems.append(f"recording {rid}: no {k}")
    pmax = edit.get("punchInMax")
    if not isinstance(pmax, (int, float)) or pmax < 1:
        problems.append("punchInMax missing or under 1.0: agree it with the director before the first cut")
        pmax = 1.0
    if not edit.get("ranges"):
        problems.append("no ranges")
    for n, r in enumerate(edit.get("ranges") or [], 1):
        rid = r.get("rec") or next(iter(recs), None)
        if rid not in recs:
            problems.append(f"range {n}: unknown recording {rid}")
        if not r.get("out", 0) > r.get("in", 0) >= 0:
            problems.append(f"range {n}: in {r.get('in')} and out {r.get('out')}")
        for j, k in enumerate(r.get("keys") or [], 1):
            if not 0 <= k.get("at", 0) < r.get("out", 0) - r.get("in", 0):
                problems.append(f"range {n} key {j}: at {k.get('at')} s is outside the range")
            for z in [k.get("zoom", 1.0)] + ([k["h"]["zoom"]] if "zoom" in (k.get("h") or {}) else []):
                if z > pmax + 1e-9:
                    problems.append(f"range {n} key {j}: zoom {z} is above punchInMax {pmax}")
                if z < 1.0:
                    problems.append(f"range {n} key {j}: zoom {z} is under 1.0 (wider than the recording)")
            for c in ("cx", "cy"):
                if not 0 <= k.get(c, 0.5) <= 1:
                    problems.append(f"range {n} key {j}: {c} {k.get(c)} is not a fraction")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit", help="the Short's edit file, 14-shorts/<id>.edit.json (templates/real-short.json.tmpl)")
    ap.add_argument("--write", metavar="DIR", help="write the commands as shell scripts into DIR, new files only "
                    "(14-shorts/out/commands/ or a scratch folder outside the repository)")
    ap.add_argument("--only", choices=sorted(ASPECTS), help="one aspect only")
    ap.add_argument("--dry-run", action="store_true", default=True, help="print only (the default)")
    a = ap.parse_args()
    with open(a.edit, encoding="utf-8") as f:
        edit = json.load(f)
    problems, warnings = [], []
    check(edit, problems)
    if problems:
        for p in problems:
            print("REFUSED", p)
        sys.exit(1)
    aspects = [a.only] if a.only else [x for x in ("vertical", "horizontal")
                                        if x == "vertical" or edit.get("horizontal", True)]
    total = sum(r["out"] - r["in"] for r in edit["ranges"])
    print(f"{edit.get('id', 'short')}: {len(edit['ranges'])} ranges, {total:.2f} s, punchInMax {edit['punchInMax']}")
    for asp in aspects:
        cmd, out = build(edit, asp, problems, warnings)
        text = "#!/bin/sh\n# written by punch_in.py from " + os.path.basename(a.edit) + "; ffmpeg -n never overwrites\n" \
               + " ".join(shlex.quote(c) for c in cmd) + "\n"
        print(f"\n# {asp} -> {out}\n" + text)
        if a.write:
            os.makedirs(a.write, exist_ok=True)
            dest = os.path.join(a.write, f"{edit.get('id', 'short')}-{'9x16' if asp == 'vertical' else '16x9'}.sh")
            if os.path.exists(dest):
                sys.exit(f"{dest} exists: choose a new folder or id")
            with open(dest + ".part", "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(dest + ".part", dest)
            print(f"wrote {dest}")
    for w in sorted(set(warnings)):
        print("WARN", w)


if __name__ == "__main__":
    main()
