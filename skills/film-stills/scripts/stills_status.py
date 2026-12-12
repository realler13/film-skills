#!/usr/bin/env python3
"""stills_status: which stills of a film exist on disk, how large they are, and which are missing.

Reads one JSON data file and reports every still it names: reference sheets, place plates, props, first frames and
last frames. Standard library only; reads the data file and image headers, writes nothing unless --out is given.

Two data shapes are understood, and both can sit in one file:

  1. Any object, at any depth, that has a "file" ending in .png, .jpg, .jpeg or .webp and also a "prompt" or an
     "images" list. This is the shape of a shot data file such as 06-production/shot-inputs.json, with paths
     relative to the film's root (the folder standard of film-project, references/layout.md):
       {"sheets": [{"id": "look-a", "file": "07-sheets/out/looks/a.png", "images": ["07-sheets/out/cast/C01.png"], "prompt": "..."}],
        "places": [{"id": "lobby", "file": "07-sheets/out/sets/lobby.png", "prompt": "..."}],
        "shots":  [{"id": "S120", "still":     {"file": "08-frames/out/current/S120-start.png", "images": [...], "prompt": "..."},
                                  "lastFrame": {"file": "08-frames/out/current/S120-end.png",
                                                "images": ["08-frames/out/current/S120-start.png"], "prompt": "..."}}]}
     The group is the top-level key ("sheets", "places", "shots" ...), the id is the nearest "id" above the entry,
     and the keys between the two are shown after it ("still", "lastFrame", or "r3.still" for a kept earlier round).
  2. A "stills" object keyed by id, {"S1": {"prompt": "...", "images": [...], "from": "S0", "aspect": "16:9"}}, with no
     "file": the still is expected at <frames-dir>/<id>.png (the layout of the Claudia kit's book.json; MIT,
     claudia.gallery). Under the folder standard the kit's book sits at 08-frames/out/kit/book.json.

For each still: made or missing, pixel size, whether it meets --min and its aspect ratio, and whether every image it
attaches (its "images", and "from") exists, because a still cannot be made before the sheet, plate or prop it attaches.

Paths are read against --root. By default that is the film's root (the nearest folder above the data file that holds
project.json), because the standard writes every path inside JSON relative to it; a data file inside an out/ folder
(the kit's book) or outside any film is read against its own folder.

Examples:
  stills_status.py 06-production/shot-inputs.json
  stills_status.py 06-production/shot-inputs.json --min 1536x864 --aspect 16:9 --only missing
  stills_status.py 08-frames/out/kit/book.json --frames-dir frames --json
Exit code: 0, or 1 with --strict when a still is missing, too small, off ratio or lacks an attachment.
"""
import argparse, json, re, struct, subprocess, sys
from pathlib import Path

IMG = re.compile(r"\.(png|jpe?g|webp)$", re.I)


def image_size(path):
    """(width, height) from the file's header, or None. PNG, JPEG and WebP without any library; ffprobe as a fallback."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b: break
                    if b != b"\xff": continue
                    m = f.read(1)
                    while m == b"\xff": m = f.read(1)
                    if not m: break
                    k = m[0]
                    if k in (0xD8, 0x01) or 0xD0 <= k <= 0xD7: continue
                    n = struct.unpack(">H", f.read(2))[0]
                    if 0xC0 <= k <= 0xCF and k not in (0xC4, 0xC8, 0xCC):
                        h, w = struct.unpack(">HH", f.read(5)[1:5]); return w, h
                    f.seek(n - 2, 1)
            if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                kind = head[12:16]
                if kind == b"VP8X":
                    return (int.from_bytes(head[24:27], "little") + 1, int.from_bytes(head[27:30], "little") + 1)
                if kind == b"VP8 ":
                    w, h = struct.unpack("<HH", head[26:30]); return w & 0x3FFF, h & 0x3FFF
                if kind == b"VP8L":
                    v = int.from_bytes(head[21:25], "little"); return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    except (OSError, struct.error):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                              "-of", "csv=p=0:s=x", str(path)], capture_output=True, text=True, timeout=30).stdout.strip()
        w, h = out.split("x")[:2]; return int(w), int(h)
    except Exception:
        return None


def collect(data, frames_dir):
    """-> [{"group", "id", "role", "file", "images", "aspect"}] in the order of the data file."""
    found = []

    def walk(o, group, near_id, trail):
        if isinstance(o, dict):
            own = isinstance(o.get("id"), (str, int))
            near, trail = (o["id"], []) if own else (near_id, trail)
            f = o.get("file")
            if isinstance(f, str) and IMG.search(f) and ("prompt" in o or isinstance(o.get("images"), list)):
                found.append(dict(group=group or "", id=str(near) if near is not None else "", role=".".join(trail), file=f,
                                  images=[x for x in (o.get("images") or []) if isinstance(x, str)], aspect=o.get("aspect")))
            for k, v in o.items():
                if group is None and k == "stills" and isinstance(v, dict) and all(isinstance(x, dict) for x in v.values()):
                    for sid, st in v.items():
                        if "file" in st: walk(st, "stills", sid, []); continue
                        src = st.get("from")
                        imgs = ([src if IMG.search(src) else f"{frames_dir}/{src}.png"] if isinstance(src, str) else []) + \
                               [x for x in (st.get("images") or []) if isinstance(x, str)]
                        found.append(dict(group="stills", id=sid, role="edit" if src else "", file=f"{frames_dir}/{sid}.png",
                                          images=imgs, aspect=st.get("aspect")))
                    continue
                walk(v, k if group is None else group, near, trail if group is None else trail + [k])
        elif isinstance(o, list):
            for v in o: walk(v, group, near_id, trail)

    walk(data, None, None, [])
    seen, uniq = set(), []
    for r in found:                                   # a data file that keeps a shot's history may name one file twice
        if (r["file"], r["id"], r["role"]) in seen: continue
        seen.add((r["file"], r["id"], r["role"])); uniq.append(r)
    return uniq


def default_root(data_path):
    """The film's root (nearest folder above with project.json), unless the file sits in an out/ folder or no film."""
    here = data_path.resolve().parent
    for d in [here] + list(here.parents):
        if (d / "project.json").is_file():
            return data_path.parent if "out" in here.relative_to(d).parts else d
    return data_path.parent


def ratio(text):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*", str(text or ""))
    return float(m.group(1)) / float(m.group(2)) if m and float(m.group(2)) else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="the JSON data file that names the stills")
    ap.add_argument("--root", help="folder the data file's paths are relative to (default: the film's root, the nearest "
                    "folder above the data file with project.json; the data file's own folder when it sits in an out/ "
                    "folder or in no film)")
    ap.add_argument("--frames-dir", default="frames", help='folder of <id>.png for a keyed "stills" object, relative to '
                    '--root (default: frames, the kit\'s folder beside its book, e.g. 08-frames/out/kit/frames)')
    ap.add_argument("--min", default="1536x864", metavar="WxH",
                    help="smallest size a still may have; a portrait still is compared turned (default: 1536x864)")
    ap.add_argument("--aspect", metavar="W:H", help="aspect ratio expected of the stills in --aspect-groups, for example 16:9; "
                    "a still's own \"aspect\" in the data file wins")
    ap.add_argument("--aspect-groups", default="shots,stills", help="comma-separated groups --aspect applies to (default: shots,stills)")
    ap.add_argument("--tolerance", type=float, default=0.01, help="relative tolerance of the aspect check (default: 0.01)")
    ap.add_argument("--only", choices=["missing", "made", "problems"], help="list only these")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--out", help="also write the JSON report to this file (refused if it exists)")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any still is missing or has a problem")
    o = ap.parse_args(argv)

    data_path = Path(o.data)
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"cannot read {o.data}: {e}")
    root = Path(o.root) if o.root else default_root(data_path)
    m = re.fullmatch(r"(\d+)x(\d+)", o.min)
    if not m: sys.exit("--min is WIDTHxHEIGHT, for example 1536x864")
    min_long, min_short = sorted((int(m.group(1)), int(m.group(2))), reverse=True)
    want = ratio(o.aspect) if o.aspect else None
    if o.aspect and not want: sys.exit("--aspect is W:H, for example 16:9")
    groups = {g.strip() for g in o.aspect_groups.split(",") if g.strip()}

    rows = []
    for r in collect(data, o.frames_dir):
        path = root / r["file"]; exists = path.is_file(); size = image_size(path) if exists else None
        problems = []
        if exists and not size: problems.append("size unreadable")
        if size:
            w, h = size
            if max(w, h) < min_long or min(w, h) < min_short: problems.append(f"smaller than {o.min}")
            own = ratio(r["aspect"]); target = own or (want if r["group"] in groups else None)
            if target and abs(w / h - target) > o.tolerance * target:
                problems.append(f"ratio {w / h:.3f}, expected {target:.3f}")
        # an "images" entry that is not an image path (a note such as "take.mp4 (source frame 108)") is not checked
        lacking = [x for x in r["images"] if IMG.search(x) and not x.startswith(("http://", "https://")) and not (root / x).is_file()]
        if lacking: problems.append("attachment missing: " + ", ".join(lacking))
        rows.append(dict(group=r["group"], id=r["id"], role=r["role"], file=r["file"], made=exists,
                         width=size[0] if size else None, height=size[1] if size else None,
                         bytes=path.stat().st_size if exists else None, attachments=len(r["images"]), problems=problems))

    made = sum(1 for r in rows if r["made"]); missing = len(rows) - made; bad = sum(1 for r in rows if r["problems"])
    ready = sum(1 for r in rows if not r["made"] and not any(p.startswith("attachment") for p in r["problems"]))
    summary = dict(stills=len(rows), made=made, missing=missing, missing_ready_to_make=ready, with_problems=bad)
    show = [r for r in rows if not o.only or (o.only == "missing" and not r["made"]) or (o.only == "made" and r["made"])
            or (o.only == "problems" and r["problems"])]
    report = dict(data=str(data_path), root=str(root), summary=summary, stills=show)
    if o.out:
        if Path(o.out).exists(): sys.exit(f"{o.out} exists: give a new name")
        Path(o.out).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if o.json:
        print(json.dumps(report, indent=1, ensure_ascii=False))
    else:
        if not rows: print('no stills found: see --help for the two shapes this reads')
        wid = max([len(f"{r['group']}/{r['id']}" + (f" {r['role']}" if r["role"] else "")) for r in show] + [5])
        for r in show:
            name = f"{r['group']}/{r['id']}" + (f" {r['role']}" if r["role"] else "")
            state = f"{r['width']}x{r['height']}" if r["width"] else ("made" if r["made"] else "MISSING")
            print(f"{name:<{wid}}  {state:<10}  {r['file']}" + ("   ! " + "; ".join(r["problems"]) if r["problems"] else ""))
        print(f"{len(rows)} stills: {made} made, {missing} missing ({ready} of them have every attachment and can be made now), "
              f"{bad} with a problem")
    if o.strict and (missing or bad): sys.exit(1)


if __name__ == "__main__":
    main()
