#!/usr/bin/env python3
"""Build the location review page, a live camera editor: 06-production/pages/locations.html by default, or --out.
It follows the pagekit rules (each question beside its view, the recommended answer pre-ticked) without pagekit.

One self-contained file: every location (geometry and cameras merged), three.js r187 from vendor/ (SHA-256
checked against vendor/three-0.187.0/SHA256SUMS; it stops on a mismatch), blockout.js and review/app.js are
embedded, so the page opens straight from file:// (module scripts cannot load from file://, so a small loader
turns the embedded blocks into blob modules). The first frames stay external, linked relative to the page from
the film's firstFramePattern (08-frames/out/current/<ID>-start.png). The same file works through
`bash scripts/blockout.sh render --serve`. The page never writes scene files: the director's marks, answers, notes and saved
cameras live in the browser and leave it through Export (schema film-blockout-review/1), which apply_review.py
writes back.

  python3 scripts/build_page.py [PROJECT]                       writes <productionPages>/locations.html
  python3 scripts/build_page.py [PROJECT] --check              checks the inputs and review-choices.json, writes nothing
  python3 scripts/build_page.py --scenes DIR --out FILE.html   one-file scenes, outside a film project

Inputs, all read-only: <blockouts>/<L##>/<L##>.json and cameras.json; <blockouts>/review-choices.json (quick
answers, optional); shot-inputs.json (the "place" line per shot); project.json "title", "slug" and an optional
"blockout" map (title, storageKey, exportPrefix, priorLabel); --prior FILE: earlier verdicts on the first frames,
as JSON {"S010": {"verdict": "REDO", "fault": "..."}} or a Markdown table whose rows start "| S010 | REDO | ...
| fault |" (verdict GO, PASS, FIX or REDO). --thumbs PATTERN adds small images shown first (for example
"08-frames/out/thumbs/{id}.webp", relative to the project root).

Guards (exit 2): a shot without a camera, a shot id in two locations, a review-choices.json id that is not a
shot, more than 8 answers for a shot (keys 1 to 9 include "Other"), an em-dash in the output, a page over 4 MB.
Warnings: a question with " or " and no choices; a shot and its -ALT with different choices. Written beside the
target and renamed into place. Standard library; imports blockout_data.py from its own folder.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(HERE))
import blockout_data as B  # noqa: E402

VENDOR = HERE / "vendor" / "three-0.187.0"
MAX_BYTES = 4 * 1024 * 1024
EM_DASH = "\u2014"


def clean(v):
    """Data text shown in the page: no em-dashes (house rule), recursively."""
    if isinstance(v, str):
        return v.replace(" " + EM_DASH + " ", ", ").replace(EM_DASH, ", ")
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    return v


def short_name(name):
    return re.split(r"\s*\(", name, maxsplit=1)[0].strip() or name


def read_prior(path):
    """Earlier verdicts per shot id -> [verdict, hands, fault]."""
    if not path:
        return {}
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix == ".json":
        out = {}
        for k, v in json.loads(text).items():
            if isinstance(v, dict) and v.get("verdict"):
                out[k] = [str(v["verdict"]).upper(), v.get("hands", ""), v.get("fault", "")]
        return out
    rows = {}
    for line in text.splitlines():
        m = re.match(r"^\|\s*([A-Za-z]*\d+[A-Za-z0-9-]*)\s*\|\s*(GO|PASS|FIX|REDO)\s*\|([^|]*)\|([^|]*)\|", line)
        if m:
            rows[m[1]] = [m[2], m[3].strip(), m[4].strip()]
    return rows


def rel_url(page_dir, target):
    return os.path.relpath(target, page_dir).replace(os.sep, "/")


def load(a, proj):
    locs = B.load_locations(blockouts=a.blockouts, scenes_dir=a.scenes)
    if not locs:
        raise SystemExit(f"no locations found in {a.scenes or a.blockouts}")
    page_dir = Path(a.out).resolve().parent
    places = {}
    if proj:
        for r in B.read_rows(proj.p("shotInputs")):
            places[r["id"]] = r.get("place", "")
    prior = read_prior(a.prior)
    choices = {}
    if a.choices and Path(a.choices).is_file():
        choices = json.loads(Path(a.choices).read_text(encoding="utf-8"))
    choices = {k: v for k, v in choices.items() if not k.startswith("_")}
    scenes, sets, shots, problems, warnings = {}, [], {}, [], []
    for L in locs:
        scenes[L.key] = L.merged()
        ids = []
        for s in L.shots:
            sid = s.get("id")
            if not sid:
                problems.append(f"{L.key}: a shot without an id")
                continue
            if not s.get("camera"):
                problems.append(f"{L.key} {sid}: no camera")
                continue
            if sid in shots:
                problems.append(f"{L.key} {sid}: shot id also in {shots[sid]['set']}")
            base, group = B.base_id(sid), B.group_id(sid)
            meta = {"set": L.key, "base": base, "group": group, "alt": sid != base, "setup": s.get("setup", ""),
                    "place": places.get(base, ""), "prior": prior.get(base),
                    "applied": (s.get("review") or {}).get("verdict") or ""}
            if proj:
                full = proj.p("firstFramePattern", id=base)
                if full.exists():
                    meta["full"] = rel_url(page_dir, full)
                if a.thumbs:
                    th = proj.root / a.thumbs.format(id=base)
                    if th.exists():
                        meta["thumb"] = rel_url(page_dir, th)
                out_dir = Path(a.blockouts or a.scenes) / "out" / L.key
                meta["guide"] = rel_url(page_dir, out_dir / f"{sid}-guide.png")
            shots[sid] = meta
            ids.append(sid)
            q = s.get("decision") or ""
            if " or " in q and sid not in choices:
                warnings.append(f'{sid}: the question has an "or" but review-choices.json has no entry')
        ids.sort(key=lambda i: (B.id_key(i), i))
        first = min((B.id_key(i) for i in ids), default=("~", 0, ""))
        name = L.geo.get("name", L.key)
        sets.append({"key": L.key, "name": short_name(name), "full": name, "shots": ids, "first": list(first)})
    sets.sort(key=lambda x: (x["first"], x["key"]))
    for s in sets:
        s.pop("first")
    for k, v in choices.items():
        if k not in shots:
            problems.append(f"review-choices.json: {k} is not a shot")
        elif not isinstance(v, list) or not all(isinstance(c, dict) and c.get("id") and c.get("label") for c in v):
            problems.append(f"review-choices.json: {k} needs a list of {{id, label}}")
        elif len(v) > 8:
            problems.append(f"review-choices.json: {k} has more than 8 answers (keys 1 to 9 include Other)")
        elif sum(1 for c in v if c.get("default")) != 1:
            warnings.append(f"review-choices.json: {k} should mark exactly one answer \"default\": true (the recommendation)")
    for sid, m in shots.items():
        partner = m["group"] if sid != m["group"] else sid + "-ALT"
        if partner in shots and sid < partner and choices.get(sid) != choices.get(partner):
            warnings.append(f"{sid} and {partner} share one answer. Give both the same choices")
    return scenes, sets, shots, choices, problems, warnings


def vendor_files():
    sums = {}
    for line in (VENDOR / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            sums[name] = h
    out = {}
    for name in ("three.core.js", "three.module.js"):
        data = (VENDOR / name).read_bytes()
        got = hashlib.sha256(data).hexdigest()
        if sums.get(name) != got:
            raise SystemExit(f"{name}: SHA-256 {got} does not match vendor SHA256SUMS ({sums.get(name)}); stopping")
        out[name] = data.decode("utf-8")
    return out


def embed_text(text, name):
    """Make text safe inside <script type="text/plain">; the loader reverses both escapes exactly."""
    for bad in ("<\\/script", "<\\!--"):
        if bad in text:
            raise SystemExit(f"{name} contains {bad!r}, which the loader escape cannot round-trip")
    return text.replace("</script", "<\\/script").replace("<!--", "<\\!--")


def json_block(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


LOADER = r"""
const block = (n) => {
  const el = document.querySelector('script[data-module="' + n + '"]');
  return el.textContent.split('<\\' + '/script').join('<' + '/script').split('<\\' + '!--').join('<' + '!--');
};
const blob = (t) => URL.createObjectURL(new Blob([t], { type: 'text/javascript' }));
const swap = (t, from, to) => {
  if (!t.includes(from)) throw new Error('loader: import ' + from + ' not found');
  return t.split(from).join(JSON.stringify(to));
};
try {
  const core = blob(block('three.core.js'));
  const three = blob(swap(block('three.module.js'), '"./three.core.js"', core));
  const blockout = blob(swap(block('blockout.js'), "'./vendor/three-0.187.0/three.module.js'", three));
  let app = swap(block('review/app.js'), "'../vendor/three-0.187.0/three.module.js'", three);
  app = swap(app, "'../blockout.js'", blockout);
  import(blob(app)).catch((e) => window.__bootError(e));
} catch (e) { window.__bootError(e); }
"""

BOOT_ERROR = r"""
window.__bootError = (e) => {
  window.__error = String((e && e.stack) || e);
  const box = document.getElementById('boot');
  if (box) { box.hidden = false; box.querySelector('pre').textContent = window.__error; }
  console.error(e);
};
"""

SKELETON = (HERE / "review" / "skeleton.html")


def build(scenes, sets, shots, choices, config, sources):
    vend = vendor_files()
    blockout = (HERE / "blockout.js").read_text(encoding="utf-8")
    app = (HERE / "review" / "app.js").read_text(encoding="utf-8")
    css = (HERE / "review" / "app.css").read_text(encoding="utf-8")
    built = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    # shown at the top and exported as pageBuilt, on the director's clock (director, 12 Dec 2026, every page)
    page_built = datetime.datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M PT")
    skeleton = (SKELETON.read_text(encoding="utf-8").replace("{{TITLE}}", esc(config["title"]))
                .replace("{{BUILT}}", page_built))
    data = clean({"built": built, "pageBuilt": page_built, "page": "locations.html", "config": config, "scenes": scenes, "sets": sets,
                  "shots": shots, "choices": choices})
    modules = "".join(
        f'<script type="text/plain" data-module="{name}">{embed_text(text, name)}</script>\n'
        for name, text in (("three.core.js", vend["three.core.js"]), ("three.module.js", vend["three.module.js"]),
                           ("blockout.js", blockout), ("review/app.js", app)))
    n = len(shots)
    return f"""<!doctype html>
<!-- generated by film-blockout scripts/build_page.py from {esc(sources)}; do not edit -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(config['title'])}</title>
<meta name="description" content="Interactive review of {n} location blockout cameras: live plan, live camera view, first frame, and the director's answer for each shot.">
<style>{css}</style>
</head>
<body>
{skeleton}
<script type="application/json" id="review-data">{json_block(data)}</script>
{modules}<script>{BOOT_ERROR}</script>
<script type="module">{LOADER}</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", help="film project root (default: the folder holding project.json above here)")
    ap.add_argument("--blockouts", help="blockouts folder (default: project.json paths.blockouts)")
    ap.add_argument("--scenes", help="a folder of one-file scenes instead of the split form")
    ap.add_argument("--out", help="page to write (default: <productionPages>/locations.html)")
    ap.add_argument("--choices", help="quick answers (default: <blockouts>/review-choices.json)")
    ap.add_argument("--prior", help="earlier first-frame verdicts: JSON or a Markdown table")
    ap.add_argument("--thumbs", help="small first-frame images, a pattern with {id}, relative to the project root")
    ap.add_argument("--title", help="page title (default: project.json blockout.title, else '<title> location review')")
    ap.add_argument("--check", action="store_true", help="check the inputs only; write nothing")
    a = ap.parse_args()
    root = Path(a.project) if a.project else B.find_project()
    proj = B.Project(root) if root else None
    if not a.scenes and not proj and not a.blockouts:
        ap.error("no project.json found: pass PROJECT, --blockouts or --scenes")
    if not a.blockouts and not a.scenes:
        a.blockouts = str(proj.p("blockouts"))
    if not a.out:
        if not proj:
            ap.error("pass --out outside a film project")
        a.out = str(proj.p("productionPages") / "locations.html")
    if not a.choices:
        a.choices = str(Path(a.blockouts or a.scenes) / "review-choices.json")
    config = proj.config() if proj else {"title": "Location review", "storageKey": "film-blockout-review-v1",
                                         "exportPrefix": "blockout-review", "priorLabel": "first frames"}
    if a.title:
        config["title"] = a.title
    scenes, sets, shots, choices, problems, warnings = load(a, proj)
    for w in warnings:
        print("warning: " + w, file=sys.stderr)
    if problems:
        print("problems:\n  " + "\n  ".join(problems), file=sys.stderr)
        raise SystemExit(2)
    asked = sum(1 for sc in scenes.values() for s in sc["shots"] if s.get("decision"))
    frames = sum(1 for m in shots.values() if m.get("full") or m.get("thumb"))
    print(f"{len(sets)} locations, {len(shots)} shot cameras, {asked} questions, {len(choices)} answer sets, "
          f"{frames} with a first frame, {len(warnings)} warnings")
    vendor_files()
    if a.check:
        return
    src = (proj.relpath(a.blockouts) if proj and a.blockouts else a.scenes or a.blockouts) + "/L##/L##.json and cameras.json"
    html = build(scenes, sets, shots, choices, config, src)
    if EM_DASH in html:
        i = html.index(EM_DASH)
        raise SystemExit(f"em-dash in the output near: {html[max(0, i - 60):i + 20]!r}")
    size = len(html.encode("utf-8"))
    if size > MAX_BYTES:
        raise SystemExit(f"page is {size} bytes, over the 4 MB limit")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(html, encoding="utf-8")
    os.replace(tmp, out)
    print(f"wrote {proj.relpath(out) if proj else out} ({size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
