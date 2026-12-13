#!/usr/bin/env python3
"""check_round: the file checks a stills round must pass before its review is read or its picks are used.

Walks one round folder (a sheet round, a fix round, a follow-up or a first-frame batch) and its picks file, and
reports what a reviewer should never have to find by eye. In a film under the folder standard
(film-project/references/layout.md) a round folder is 07-sheets/out (sheet rounds) or 08-frames/out/bNN (a batch of first frames),
and the picks and jobs files are found from it: the stage's picks.json, and its tasks/jobs-<round>.json or
tasks/jobs.json. Standard library only; reads files and writes nothing
unless --out is given. Exit 0 when nothing is found, 1 on any finding, 2 on a usage error.

Findings:
  missing        a recorded file, attachment or required digest is missing, or a supplied log is empty
  changed        a file's SHA-256 differs from the hash recorded in the picks file, the jobs file or a review
                 (the file was rewritten after it was registered or reviewed)
  duplicate      two or more different files are byte-identical (film 7: every "-pick2" was a copy of its base,
                 and two plates were one file under two names). A pick identical to its own source try is fine,
                 and so is a group with at most one file outside the kept-copy folders (tries/, prior/, pre/,
                 evidence/, film 7's still-tries/, or a "-pre-" archive name): a try that became the pick, or a replaced pick
                 kept by digest, is a copy on purpose (--all-dup reports those too). Pass --allow-dup for an
                 intended reuse (a shot whose row asks for another shot's frame)
  small          a pick is below the size floor (--min, default 1280x720)
  blown-up       a pick enlarges its source past --max-scale (default 1.5): either its recorded source try is
                 much smaller, or the pick records the crop it was cut from ("crop": [x, y, w, h] or
                 "sourceArea": [w, h]). Film 7 flagged crops enlarged 2.93x and 3.33x; 1.15x passed.

The picks file may be either shape:
  {"H010": {"file": "08-frames/out/current/H010-start.png", "sha256": "...",
            "source": "08-frames/out/b01/tries/H010-start-r01.png", "archive": "08-frames/out/pre/H010-pre-step3.png",
            "tries": {"H010-start-r01.png": "<sha256>"}, "check": "..."}}
  [{"id": "C01", "file": "07-sheets/out/cast/C01.png", "sha256": "...", "attempt": 2, "check": "..."}]
A jobs file (list of {"id", "refs": [...], "dest", "inputSha256": {path: sha}, "sha256"}) is read when present.

Paths inside these files are tried against --root, the film's root (the folder above the numbered stage folder that
holds the round; the standard writes every path relative to it), the picks file's folder, the round folder and up to
three of its parents, in that order, so an older picks file written relative to its own folder still resolves.

A review file (--review, repeatable) may be JSON ({path: sha256} or a list of {"file", "sha256"}) or Markdown: any
line that names exactly one image path in backticks and one hex string of 8 or more characters (a shortened
"dd20acf5..." counts as a prefix) is read as "this file had this hash when it was reviewed".

Examples:
  python3 check_round.py 08-frames/out/b01
  python3 check_round.py 07-sheets/out --review 07-sheets/reviews/SHEETS-r02.md --min 0x0
  python3 check_round.py 08-frames/out/b02 --review 08-frames/reviews/FRAMES-b02.md --allow-dup H596
"""
import argparse, hashlib, json, re, struct, sys
from pathlib import Path

IMAGE = {".png", ".jpg", ".jpeg", ".webp"}
KEPT_DIRS = {"tries", "still-tries", "prior", "pre", "evidence"}
STAGE = re.compile(r"^\d\d-[a-z0-9-]+$")
HEX = re.compile(r"\b([0-9a-f]{8,64})(?:…|\.\.\.)?", re.I)
TICKED = re.compile(r"`([^`]+\.(?:png|jpe?g|webp))`", re.I)


def image_size(path):
    """(width, height) from a PNG, JPEG or WebP header, or None."""
    try:
        with open(path, "rb") as f:
            head = f.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b:
                        break
                    if b != b"\xff":
                        continue
                    m = f.read(1)
                    while m == b"\xff":
                        m = f.read(1)
                    if not m:
                        break
                    k = m[0]
                    if k in (0xD8, 0x01) or 0xD0 <= k <= 0xD7:
                        continue
                    n = struct.unpack(">H", f.read(2))[0]
                    if 0xC0 <= k <= 0xCF and k not in (0xC4, 0xC8, 0xCC):
                        h, w = struct.unpack(">HH", f.read(5)[1:5])
                        return w, h
                    f.seek(n - 2, 1)
            if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
                kind = head[12:16]
                if kind == b"VP8X":
                    return (int.from_bytes(head[24:27], "little") + 1, int.from_bytes(head[27:30], "little") + 1)
                if kind == b"VP8 ":
                    w, h = struct.unpack("<HH", head[26:30])
                    return w & 0x3FFF, h & 0x3FFF
                if kind == b"VP8L":
                    v = int.from_bytes(head[21:25], "little")
                    return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    except (OSError, struct.error):
        return None
    return None


_sha_cache = {}


def sha256(path):
    key = str(Path(path).resolve())
    if key not in _sha_cache:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        _sha_cache[key] = h.hexdigest()
    return _sha_cache[key]


def same_hash(actual, recorded):
    r = recorded.lower().rstrip(".…")
    return len(r) >= 8 and actual.lower().startswith(r)


class Resolver:
    def __init__(self, bases):
        self.bases = []
        for b in bases:
            if b is not None and b.is_dir() and b.resolve() not in [x.resolve() for x in self.bases]:
                self.bases.append(b)

    def find(self, rel, extra=()):
        if not isinstance(rel, str) or not rel:
            return None
        p = Path(rel)
        if p.is_absolute():
            return p if p.is_file() else None
        for b in list(extra) + self.bases:
            if (b / p).is_file():
                return b / p
        return None


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def pick_entries(data):
    """-> [(id, entry)] from either picks shape."""
    if isinstance(data, dict):
        if isinstance(data.get("picks"), (list, dict)):
            return pick_entries(data["picks"])
        return [(k, v) for k, v in data.items() if isinstance(v, dict) and "file" in v]
    if isinstance(data, list):
        return [(str(v.get("id", v.get("file"))), v) for v in data if isinstance(v, dict) and "file" in v]
    return []


def review_hashes(path):
    """-> [(relative path, recorded hash)] from a review file."""
    out = []
    if path.suffix.lower() == ".json":
        data = load_json(path)
        if isinstance(data, dict):
            out += [(k, v) for k, v in data.items() if isinstance(v, str)]
        elif isinstance(data, list):
            out += [(d["file"], d["sha256"]) for d in data if isinstance(d, dict) and "file" in d and "sha256" in d]
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        files = TICKED.findall(line)
        hexes = [h for h in HEX.findall(TICKED.sub("", line)) if not h.isdigit()]   # 20261212 is a date, not a hash
        if len(files) == 1 and len(hexes) == 1:
            out.append((files[0], hexes[0]))
    return out


def stage_dir(round_dir):
    """The numbered stage folder (07-sheets, 08-frames, ...) that holds the round folder, or None."""
    for d in [round_dir.resolve()] + list(round_dir.resolve().parents):
        if STAGE.match(d.name):
            return d
    return None


def find_default(round_dir, names, stage_names=()):
    """The first of: each name in the round folder or its qa/ folder, then each stage name inside the stage folder."""
    for n in names:
        for p in (round_dir / n, round_dir / "qa" / n):
            if p.is_file():
                return p
    stage = stage_dir(round_dir)
    if stage is not None:
        for n in stage_names:
            if (stage / n).is_file():
                return stage / n
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog=__doc__.split("\n\n", 1)[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("round", help="the round folder: 07-sheets/out for sheet rounds, 08-frames/out/bNN for a batch")
    ap.add_argument("--picks", help="the picks file (default: picks.json in the round folder or its qa/ folder, else "
                    "the stage's picks.json, such as 08-frames/picks.json)")
    ap.add_argument("--jobs", help="the jobs file (default: jobs.json in the round folder or its qa/ folder, else the "
                    "stage's tasks/jobs-<round>.json or tasks/jobs.json, if any)")
    ap.add_argument("--root", help="the folder the picks file's paths are relative to (default: the film's root, then "
                    "several others)")
    ap.add_argument("--review", action="append", default=[], help="a review file recording hashes (repeatable)")
    ap.add_argument("--only", metavar="PREFIX", help="check only picks whose id starts with PREFIX (a sheet group with its own --min)")
    ap.add_argument("--min", default="1280x720", help="size floor for picks, WxH (default 1280x720; 0x0 turns it off)")
    ap.add_argument("--max-scale", type=float, default=1.5, help="largest allowed enlargement of a source (default 1.5)")
    ap.add_argument("--allow-dup", action="append", default=[],
                    help="a pick id or a path whose byte-identical copy is intended (repeatable, or comma-separated)")
    ap.add_argument("--all-dup", action="store_true",
                    help="also report copies whose other names are only in tries/, prior/ or other kept-copy folders")
    ap.add_argument("--no-walk", action="store_true", help="only check files named in the data, not every image in the folder")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    ap.add_argument("--out", help="also write the findings as JSON to this file (written beside it, then renamed)")
    a = ap.parse_args()

    round_dir = Path(a.round)
    if not round_dir.is_dir():
        print(f"check_round: not a folder: {round_dir}", file=sys.stderr)
        return 2
    try:
        min_w, min_h = (int(x) for x in a.min.lower().split("x"))
    except ValueError:
        print(f"check_round: --min must be WxH, not {a.min}", file=sys.stderr)
        return 2
    allow = {x.strip() for v in a.allow_dup for x in v.split(",") if x.strip()}

    picks_path = Path(a.picks) if a.picks else find_default(round_dir, ["picks.json"], ["picks.json"])
    jobs_path = Path(a.jobs) if a.jobs else find_default(
        round_dir, ["jobs.json"], [f"tasks/jobs-{round_dir.resolve().name}.json", "tasks/jobs.json"])
    for p, flag in ((picks_path, "--picks"), (jobs_path, "--jobs")):
        if p is not None and not p.is_file():
            print(f"check_round: {flag} file not found: {p}", file=sys.stderr)
            return 2

    parents = [round_dir] + list(round_dir.resolve().parents)[:3]
    stage = stage_dir(round_dir)
    film_root = stage.parent if stage is not None else None
    resolver = Resolver([Path(a.root) if a.root else None, film_root,
                         picks_path.parent if picks_path else None] + parents)
    findings = []

    def add(kind, item, detail):
        row = {"kind": kind, "item": item, "detail": detail}
        if row not in findings:
            findings.append(row)

    def allowed(pid, path):
        return (pid in allow or Path(path).name in allow or Path(path).stem in allow
                or any(path.endswith("/" + x.lstrip("/")) for x in allow))

    # 1. picks: present, unchanged, large enough, not blown up
    pick_files = {}   # resolved path -> pick id
    exempt_pairs = []  # sets of paths allowed to be identical (a pick and its own source try)
    picks = pick_entries(load_json(picks_path)) if picks_path else []
    if picks_path and not picks:
        add("missing", str(picks_path), "the picks file lists no entry with a \"file\"")
    elif picks and a.only:
        picks = [(pid, e) for pid, e in picks if str(pid).startswith(a.only)]
        if not picks:
            add("missing", str(picks_path), f"no pick id starts with --only {a.only!r}")
    for pid, e in picks:
        f = resolver.find(e["file"])
        if f is None:
            add("missing", pid, f"pick file {e['file']} is not on disk")
            continue
        path = str(f.resolve())
        previous = pick_files.get(path)
        if previous and not (allowed(pid, path) or allowed(previous, path)):
            add("duplicate", pid, f"same path as {previous}: {e['file']}")
        if not previous or allowed(previous, path):
            pick_files[path] = pid
        actual = sha256(f)
        if not isinstance(e.get("sha256"), str) or not e["sha256"]:
            add("missing", pid, f"no recorded hash for {e['file']}")
        elif not same_hash(actual, e["sha256"]):
            add("changed", pid, f"{e['file']} is {actual[:12]}, the picks file recorded {e['sha256'][:12]}")
        size = image_size(f)
        if size is None:
            add("small", pid, f"{e['file']}: size unreadable")
        elif size[0] < min_w or size[1] < min_h:
            add("small", pid, f"{e['file']} is {size[0]}x{size[1]}, below the floor {min_w}x{min_h}")
        group = {str(f.resolve())}
        tries = e.get("tries") or {}
        extra = [f.parent, picks_path.parent / "tries", round_dir / "tries"] if picks_path else [round_dir / "tries"]
        if isinstance(tries, dict):
            for name, rec in tries.items():
                t = resolver.find(name, extra)
                if t is None:
                    add("missing", pid, f"try {name} is not on disk")
                    continue
                group.add(str(t.resolve()))
                if not isinstance(rec, str) or not rec:
                    add("missing", pid, f"no recorded hash for try {name}")
                elif not same_hash(sha256(t), rec):
                    add("changed", pid, f"try {name} is {sha256(t)[:12]}, the picks file recorded {rec[:12]}")
        src = e.get("source")
        src_path = resolver.find(src, extra) if isinstance(src, str) else None
        if isinstance(src, str) and src_path is None:
            add("missing", pid, f"source try {src} is not on disk")
        if src_path is not None:
            group.add(str(src_path.resolve()))
        arch = e.get("archive")
        if isinstance(arch, str) and resolver.find(arch) is None:
            add("missing", pid, f"archived previous pick {arch} is not on disk (a replaced pick must be kept)")
        exempt_pairs.append(group)
        if size:
            area = None
            if isinstance(e.get("crop"), list) and len(e["crop"]) == 4:
                area = tuple(e["crop"][2:4])
            elif isinstance(e.get("sourceArea"), list) and len(e["sourceArea"]) == 2:
                area = tuple(e["sourceArea"])
            elif src_path is not None:
                area = image_size(src_path)
            if area and area[0] > 0 and area[1] > 0:
                scale = max(size[0] / area[0], size[1] / area[1])
                if scale > a.max_scale:
                    add("blown-up", pid, f"{e['file']} is {size[0]}x{size[1]} from a {area[0]}x{area[1]} source: "
                        f"enlarged {scale:.2f}x, above {a.max_scale}x")

    # 2. completed jobs: check the delivered file as well as its inputs.
    if jobs_path:
        jobs = load_json(jobs_path)
        jobs = jobs.get("jobs") if isinstance(jobs, dict) else jobs
        if not isinstance(jobs, list) or not jobs:
            add("missing", str(jobs_path), "no completed jobs")
            jobs = []
        for index, j in enumerate(jobs, 1):
            if not isinstance(j, dict):
                add("missing", str(jobs_path), f"invalid job at row {index}")
                continue
            jid = str(j.get("id", j.get("dest", index)))
            refs, digests = j.get("refs", []), j.get("inputSha256", {})
            if not isinstance(refs, list) or not all(isinstance(r, str) for r in refs) or not isinstance(digests, dict):
                add("missing", jid, "expected refs list and inputSha256 map")
                refs, digests = [], {}
            records = [("output", j.get("dest"), j.get("sha256"))]
            for ref in dict.fromkeys([*refs, *digests]):
                records.append(("attachment", ref, digests.get(ref)))
            for role, name, rec in records:
                target = resolver.find(name)
                if target is None:
                    add("missing", jid, f"{role} {name} is not on disk")
                elif not isinstance(rec, str) or not rec:
                    add("missing", jid, f"no recorded hash for {role} {name}")
                elif not same_hash(sha256(target), rec):
                    add("changed", jid, f"{role} {name} changed since the job ran "
                        f"({sha256(target)[:12]} against {rec[:12]})")

    # 3. reviews: every file reviewed is still the file that was reviewed
    for rv in a.review:
        rp = Path(rv)
        if not rp.is_file():
            print(f"check_round: review file not found: {rp}", file=sys.stderr)
            return 2
        records = review_hashes(rp)
        if not records:
            add("missing", rp.name, "no review hashes found")
        for rel, rec in records:
            f = resolver.find(rel, [rp.parent])
            if f is None:
                add("missing", rel, f"named with a hash in {rp.name} but not on disk")
            elif not isinstance(rec, str) or not rec:
                add("missing", rel, f"no hash in {rp.name}")
            elif not same_hash(sha256(f), rec):
                add("changed", rel, f"is {sha256(f)[:12]} now; {rp.name} reviewed {rec[:12]}")

    # 4. byte-identical files
    seen = {}
    paths = set(pick_files)
    if not a.no_walk:
        paths |= {str(p.resolve()) for p in round_dir.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE}
    for p in sorted(paths):
        seen.setdefault(sha256(p), []).append(p)
    for digest, group in seen.items():
        if len(group) < 2:
            continue
        group = [p for p in group if not allowed(pick_files.get(p), p)]
        if len(group) < 2:
            continue
        gs = set(group)
        if a.only and not gs & set(pick_files):   # --only: judge duplicates of the selected picks only;
            continue                               # the other picks' exemptions were not loaded
        if any(gs <= ex for ex in exempt_pairs):
            continue
        live = [p for p in group if not (KEPT_DIRS & set(Path(p).parts) or "-pre-" in Path(p).name)]
        if len(live) < 2 and not a.all_dup:
            continue
        ids = {pick_files[p] for p in group if p in pick_files}
        shown = [str(Path(p).relative_to(Path.cwd())) if Path(p).is_relative_to(Path.cwd()) else p for p in group]
        add("duplicate", ", ".join(sorted(ids)) or Path(group[0]).name,
            f"byte-identical ({digest[:12]}): " + "; ".join(shown))

    if a.out:
        out = Path(a.out)
        tmp = out.with_name(out.name + ".part")
        tmp.write_text(json.dumps(findings, indent=1) + "\n", encoding="utf-8")
        tmp.replace(out)
    if a.json:
        print(json.dumps(findings, indent=1))
    else:
        print(f"check_round: {round_dir} · {len(picks)} picks"
              + (f" · jobs {jobs_path.name}" if jobs_path else "") + f" · {len(paths)} images hashed")
        for kind in ("missing", "changed", "duplicate", "small", "blown-up"):
            rows = [x for x in findings if x["kind"] == kind]
            for x in rows:
                print(f"  {kind:9} {x['item']}: {x['detail']}")
        print(f"{len(findings)} finding(s)" if findings else "no findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
