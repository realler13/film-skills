#!/usr/bin/env python3
"""The QC record of a cut: every flag of the three QC tools, and whether it is answered.

    python3 qc-report.py --title "..." --run NAME=DIR [--run NAME=DIR ...] --review FILE [--out FILE.md] [--strict]

Each --run names a folder that holds what the tools wrote: bleed.json (qc-bleed.py), geom.json (qc-geom.py)
and/or project-supplied logos.json. --review is the hand-kept list of answers,
for example 11-cut/motion/reviews/qc-review.json: {"runs": {NAME: [rule, ...]}}, each rule

    {"tool": "geom" | "bleed" | "logos", "seg": "<segment name as the tools write it>" or "*", "kind": "FIT" (geom, logos) or "*",
     "set": "s2.top" or a prefix ending in "*", or "*", "frames": [a, b] (bleed: film frames; optional),
     "answer": "FIXED: ..." | "SEEN: ..." (looked at, and why it is not a fault)}

The first rule that matches a flag answers it. A flag no rule matches is UNREVIEWED; --strict exits 1 when any is
left. Under --strict a run's rules must name what they answer:
a rule whose "seg" or "kind" is missing or a wildcard, a geom or logos rule without its own "set", or a bleed rule
without "frames" is an error, and so is the run-wide "*" list; a rule that answers no flag is listed as STALE. The Markdown lists, per run and tool, every flag with its answer, the unreviewed ones first. Standard library.
"""
import argparse, json, os, sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

def match(pat, value):
    if pat in (None, "*"):
        return True
    if value is None:
        return False
    return value.startswith(pat[:-1]) if pat.endswith("*") else pat == value


def answer(rules, tool, seg, kind, name, frame=None):
    for r in rules:
        if r["tool"] != tool or not match(r.get("seg", "*"), seg) or not match(r.get("kind", "*"), kind) or not match(r.get("set", "*"), name):
            continue
        if r.get("frames") and frame is not None and not r["frames"][0] <= frame <= r["frames"][1]:
            continue
        return r
    return None


def flags_of(folder, strict=False):
    if strict:
        files = [folder / f"{key}.json" for key in ("geom", "bleed", "logos")]
        if not any(p.is_file() for p in files):
            sys.exit(f"{folder}: no QC results")
        for path in files:
            if not path.is_file():
                continue
            data = json.loads(path.read_text())
            if path.stem == "logos":
                measured = data.get("bugs")
            else:
                measured = data and all(seg.get("frames", 0) > 0 for seg in data.values())
                if measured and path.stem == "bleed":
                    measured = all(len(seg["rows"]) == seg["frames"] for seg in data.values())
            if not measured:
                sys.exit(f"{path}: missing or incomplete QC measurements")
    out = []
    p = folder / "geom.json"
    if p.is_file():
        for seg, v in json.loads(p.read_text()).items():
            for f in v["flags"]:
                name = f.get("set") or f.get("axis")
                detail = {k: v2 for k, v2 in f.items() if k not in ("kind", "set")}
                out.append(("geom", seg, f["kind"], name, None, json.dumps(detail, separators=(",", ":"))[:150]))
    p = folder / "bleed.json"
    if p.is_file():
        for seg, v in json.loads(p.read_text()).items():
            for r in v["rows"]:
                if r["flag"]:
                    big = max((pp[0] for k in "ABCD" for pp in r.get(k + "patches", [])), default=0)
                    areas = " ".join(f"{k}{r[k]}" for k in "ABCD" if k in r)
                    out.append(("bleed", seg, "BLEED", None, r["film"], f"film f{r['film']} (take {r['take']}): {areas}, largest patch {big} px"))
    p = folder / "logos.json"
    if p.is_file():
        for row in json.loads(p.read_text())["flags"]:
            for k in row["flags"]:
                d = f"{row['tape']} {row['mark']}" + (f": height {row['height']}, right {row['right']}, top {row['top']}" if "height" in row else "")
                out.append(("logos", row["where"], k.split(":")[0], k.split(":")[1] if ":" in k else row["mark"], None, d))   # a bare flag answers by its mark
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--title", default="QC")
    ap.add_argument("--run", action="append", required=True)
    ap.add_argument("--review", required=True)
    ap.add_argument("--intro")
    ap.add_argument("--out")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    review = json.loads(Path(a.review).read_text(encoding="utf-8"))
    L = [f"# {a.title}", ""]
    if a.intro:
        L += [Path(a.intro).read_text(encoding="utf-8").rstrip(), ""]
    left_total = 0
    bad_rules = []
    if a.strict:
        if "*" in review.get("runs", {}):
            bad_rules.append('the run-wide "*" rules')
        for spec in a.run:
            name = spec.split("=", 1)[0]
            for i, r in enumerate(review.get("runs", {}).get(name, [])):
                why = []
                if not str(r.get("answer") or "").strip():
                    why.append("no answer")
                if r.get("tool") not in ("geom", "bleed", "logos"):
                    why.append("unknown tool")
                if not r.get("seg") or "*" in r["seg"]:
                    why.append("no segment")
                if not r.get("kind") or "*" in r["kind"]:
                    why.append("no kind")
                if r.get("tool") in ("geom", "logos") and (not r.get("set") or "*" in r["set"]):
                    why.append("no set")
                frames = r.get("frames")
                if r.get("tool") == "bleed" and not (isinstance(frames, list) and len(frames) == 2
                        and all(type(n) is int for n in frames) and 0 <= frames[0] <= frames[1]):
                    why.append("no frames")
                if why:
                    bad_rules.append(f"{name} rule {i} ({r.get('tool')} {r.get('seg')}): {', '.join(why)}")
    if bad_rules:
        sys.exit("Invalid QC rules:\n" + "\n".join(bad_rules))
    for spec in a.run:
        name, folder = spec.split("=", 1)
        folder = Path(folder).expanduser()
        rules = review.get("runs", {}).get(name, []) + review.get("runs", {}).get("*", [])
        flags = flags_of(folder, a.strict)
        rows, used = [], set()
        for t, seg, kind, n, fr, detail in flags:
            rule = answer(rules, t, seg, kind, n, fr)
            if rule is not None:
                used.add(id(rule))
            rows.append((t, seg, kind, n, fr, detail, rule["answer"] if rule else None))
        stale = [r for r in review.get("runs", {}).get(name, []) if id(r) not in used]
        left = [r for r in rows if r[6] is None]
        left_total += len(left)
        L += [f"## {name}", "", review.get("about", {}).get(name, ""), ""]
        for tool in ("bleed", "geom", "logos"):
            mine = [r for r in rows if r[0] == tool]
            src = folder / f"{tool}.json"
            if not src.is_file():
                continue
            extra = ""
            if tool == "bleed":
                data = json.loads(src.read_text())
                extra = f" over {sum(v['frames'] for v in data.values())} frames of {len(data)} segments"
            if tool == "geom":
                data = json.loads(src.read_text())
                extra = f" over {sum(v['frames'] for v in data.values())} frames of {len(data)} segments"
            if tool == "logos":
                data = json.loads(src.read_text())
                extra = f" over {len(data['bugs'])} marks"
            fixed = sum(1 for r in mine if (r[6] or "").startswith("FIXED"))
            seen = sum(1 for r in mine if (r[6] or "").startswith("SEEN"))
            opened = sum(1 for r in mine if (r[6] or "").startswith("OPEN"))
            none = sum(1 for r in mine if r[6] is None)
            L += [f"### {tool}: {len(mine)} flags{extra}: {fixed} fixed, {seen} seen and answered, {opened} OPEN (not fixed, said so), {none} UNREVIEWED", ""]
            if not mine:
                L += ["No flag.", ""]
                continue
            if tool == "bleed":
                # frames grouped per segment and answer
                groups = {}
                for r in mine:
                    groups.setdefault((r[1], r[6]), []).append(r)
                L += ["| Segment | Flagged film frames | Largest patch | Answer |", "|---|---|---|---|"]
                for (seg, ans), g in sorted(groups.items(), key=lambda kv: (kv[0][1] is not None, kv[0][0])):
                    fr = sorted(x[4] for x in g)
                    big = max(int(x[5].split("largest patch ")[1].split(" ")[0]) for x in g)
                    runs, start, prev = [], fr[0], fr[0]
                    for f in fr[1:] + [None]:
                        if f is None or f != prev + 1:
                            runs.append(f"{start}" if start == prev else f"{start}-{prev}")
                            start = f
                        prev = f
                    L.append(f"| {seg} | {len(fr)}: {', '.join(runs)} | {big} px | {ans or '**UNREVIEWED**'} |")
            else:
                L += ["| Segment | Flag | Where | Measured | Answer |", "|---|---|---|---|---|"]
                for r in sorted(mine, key=lambda r: (r[6] is not None, r[1], r[2], r[3] or "")):
                    L.append(f"| {r[1]} | {r[2]} | {r[3] or ''} | `{r[5]}` | {r[6] or '**UNREVIEWED**'} |")
            L.append("")
        if stale:
            L += [f"### Stale rules ({len(stale)}): they answer no flag of this run", ""]
            L += [f"- {r['tool']} {r.get('seg')} {r.get('kind', '')} {r.get('set', '')} {r.get('frames', '')}".rstrip() for r in stale] + [""]
        print(f"{name}: {len(rows)} flags, {len(left)} unreviewed, {len(stale)} stale rules")
    L[1:1] = ["", f"{left_total} unreviewed flags across {len(a.run)} runs."]
    text = "\n".join(L) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print("wrote", a.out)
    if a.strict and left_total:
        sys.exit(f"{left_total} flags are unreviewed")


if __name__ == "__main__":
    main()
