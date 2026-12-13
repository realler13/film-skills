#!/usr/bin/env python3
"""Build the cut review page: one offline HTML page per cut version, for the director to watch the cut and
read what happened to his last notes.

    python3 build_cut_review.py 11-cut/edit-decisions.json --film 11-cut/out/film-rough-v4b.mp4 \\
        --takes 09-takes/takes.json --verdicts 09-takes/verdicts.json \\
        --lip 12-notes/lip-table-v4b.json \\
        --response 12-notes/response-v4b.json --iterations 12-notes/iterations.json \\
        --reuse 12-notes/reuse-v4b.json --strips 11-cut/out/pool --sheets 11-cut/out/v4b \\
        --out 12-notes/pages/review-v4b.html
    python3 build_cut_review.py 11-cut/edit-decisions.json --film 11-cut/out/film-rough-v4b.mp4 --check

Run from the film root (the numbered folder standard of film-project, references/layout.md): the edit and the
cuts are in 11-cut/, takes and verdicts in 09-takes/, the notes files in 12-notes/, and the page goes to
12-notes/pages/review-<version>.html (the default).

Every input except the edit and the film is optional (--verdicts is required once the edit uses a take); a section
whose file is not given says so on the page.
The page computes no fact of its own: it shows what the other skills wrote.

  EDIT          film-conform's edit-decisions JSON (segments with n, in, out, section, lyric, source, reason;
                optional top-level "acts": [{"name", "in", "out", "what"}], "archive", "open")
  --film        the clean cut (relative to --root). --labelled defaults to <film>-labelled.<ext> when it exists
  --takes       film-takes' 09-takes/takes.json ({"takes": {"S030-t02": {"shot", "file", "seconds", ...}}})
  --verdicts    film-takes' 09-takes/verdicts.json ({"takes": {name: {"verdict", "windows", "why", ...}}})
  --lip         film-takes' lip table, 12-notes/lip-table-<ver>.json ({"cut", "rows": [{"segment", "master", "line", "take", "speed",
                "residualMs", "verdict", "strip", "note"}]}); strip paths are relative to that file
  --response    film-conform's 12-notes/response-<ver>.json ({"rows": [{"note", "said", "at", "kind", "status",
                "routedTo", "changed", "checked"}], "notClean", "notChecked"})
  --iterations  film-conform's 12-notes/iterations.json ({"builds": [{"version", "date", "segments": [...]}]})
  --reuse       film-conform's reuse table (check_edit.py --reuse-json): {"reuse": [{"file", "uses",
                "maxSameMoment", "segments"}]}; the rule shown is a file at most 3 times, a moment at most twice
  --strips DIR  (relative to --root, like --film; 11-cut/out/pool) thumbnail strips of the pool, one <take or clip id>.jpg each (take_strip.py)
  --sheets DIR  (relative to --root; 11-cut/out/<ver>) contact-*.jpg (one frame per segment) and persec-*.jpg (one frame per second): cut_sheets.py

Rules kept: nothing autoplays (preload="metadata", a jump pauses and seeks); the clean/labelled switch keeps
the playhead and the paused state; every link is relative and checked against the disk, and a missing file
the page would link to fails the build (a strip or sheet that is not there is shown as text, not linked);
written to a .part file and renamed. Standard library only. Exit 0 written (or --check passed), 1 a check
failed, 2 bad input.
"""
import argparse
import html
import json
import os
import re
import sys
sys.dont_write_bytecode = True   # importing pagekit must not leave __pycache__ in the skill folder
from pathlib import Path

import pagekit as K

E = html.escape


def layout_rel(root, key, default):
    """A path of the film folder standard (film-project references/layout.md, templates/layout.json "paths"),
    relative to the film root, overridden by the film's own project.json "paths" when it maps that key."""
    try:
        paths = json.loads((Path(root) / "project.json").read_text(encoding="utf-8")).get("paths") or {}
    except (OSError, ValueError, AttributeError):
        paths = {}
    return paths.get(key, default)


def load(path, what):
    if not path:
        return None
    p = Path(path)
    if not p.is_file():
        sys.exit(f"build_cut_review: {what} {path} not found")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        sys.exit(f"build_cut_review: {what} {path} is not JSON: {err}")


def mmss(seconds):
    seconds = max(0.0, float(seconds))
    return f"{int(seconds // 60)}:{seconds % 60:05.2f}"


def source_id(src, archive):
    """The same label film-conform's check_edit.py writes into iterations.json."""
    kind = src.get("kind")
    if src.get("label"):
        return src["label"]
    if kind in ("take", "freeze"):
        return f"{src.get('clip', Path(src.get('file', '?')).stem)} t{src.get('take', '?')}"
    if kind == "archive":
        return src.get("archive", "?")
    if kind == "code":
        return f"{src.get('piece', '?')} {src.get('version', '')}".strip()
    if kind == "slate":
        return f"SLATE {src.get('open', '?')}"
    return "BLACK"


def shot_of(stem):
    """The shot part of a take file name: S030-t02 (numbered-v1) or S030-take2 (older films) -> S030."""
    return re.sub(r"-t(?:ake)?\d+$", "", stem)


def take_names(src):
    """'S030 t1' as check_edit.py writes it -> the file names that take can have."""
    m = re.fullmatch(r"(.+) t(\d+)", src)
    return [f"{m[1]}-t{int(m[2]):02d}", f"{m[1]}-take{m[2]}"] if m else []


def shot_key(src):
    """What a segment's history is grouped by: the clip (shot) of a take, the piece of code, the archive id."""
    kind = src.get("kind")
    if kind in ("take", "freeze"):
        return src.get("clip") or shot_of(Path(src.get("file", "?")).stem)
    if kind == "code":
        return src.get("piece", "?")
    if kind == "archive":
        return src.get("archive", "?")
    return None


def take_name(src):
    if src.get("kind") in ("take", "freeze") and src.get("file"):
        return Path(src["file"]).stem
    if src.get("clip") and src.get("take") is not None:
        return f"{src['clip']}-t{int(src['take']):02d}"
    return None


def take_keys(src):
    """take_name and, for a clip and take number, the older -takeN name too (films before numbered-v1)."""
    n = take_name(src)
    old = f"{src['clip']}-take{src['take']}" if src.get("clip") and src.get("take") is not None and not src.get("file") else None
    return [k for k in (n, old) if k]


class Page:
    def __init__(self, root, out):
        self.root = Path(root).resolve()
        self.outdir = Path(out).resolve().parent
        self.missing = []
        self.links = 0

    def rooted(self, path):
        """A media path as the page resolves it: absolute, or relative to --root."""
        p = Path(path)
        return p if p.is_absolute() else self.root / p

    def href(self, path, base=None, need=True):
        """Relative link from the page to a file; None (and, when need, a recorded failure) if it is not on disk."""
        if not path:
            return None
        p = Path(path)
        p = p if p.is_absolute() else (Path(base) if base else self.root) / p
        p = p.resolve()
        if not p.exists():
            if need:
                self.missing.append(str(path))
            return None
        self.links += 1
        return E(os.path.relpath(p, self.outdir), quote=True)


STYLE = """
.player{position:sticky;top:0;z-index:3;background:var(--bg);padding:6px 0}video{display:block;width:100%;max-height:62vh;background:#000}
button{font:inherit;font-size:13px;background:var(--chip);color:var(--ink);border:1px solid var(--line);border-radius:4px;padding:4px 9px;margin:3px 3px 0 0;cursor:pointer}
button.on{background:var(--accent);color:#fff;border-color:var(--accent)}button small{color:var(--mute)}#now{font:600 13px ui-monospace,monospace;margin-left:8px}
table{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0 20px}td,th{border:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}
tr.ok td{background:color-mix(in srgb,var(--ok) 15%,var(--card))}tr.mid td{background:color-mix(in srgb,var(--warn) 15%,var(--card))}tr.bad td{background:color-mix(in srgb,var(--bad) 15%,var(--card))}tr.jump{cursor:pointer}tr.here td{outline:2px solid var(--accent)}
.scroll{max-height:380px;overflow:auto}.wide{overflow-x:auto}img{max-width:100%}.pool img{width:420px}small,.mut{color:var(--mute)}a{color:var(--accent)}
details{margin:4px 0}summary{cursor:pointer}code{font-size:12px}.sheets img{display:block;margin:6px 0}
@media (max-width:700px){.player{position:static}td,th{font-size:12px}}
"""

SCRIPT = """
const v=document.getElementById('v'),now=document.getElementById('now'),SEG=JSON.parse(document.getElementById('segs').textContent);
function seg(t){return SEG.find(s=>t>=s[1]&&t<s[2])}
function show(){const t=v.currentTime,s=seg(t);now.textContent=(Math.floor(t/60))+':'+(t%60).toFixed(2).padStart(5,'0')+(s?'  #'+s[0]+' '+s[3]:'');
 document.querySelectorAll('tr.here').forEach(r=>r.classList.remove('here'));if(s){const r=document.getElementById('seg-'+s[0]);if(r)r.classList.add('here')}}
// A jump pauses and seeks; it never starts playback.
function jump(t){v.pause();v.currentTime=Math.max(0,+t+0.001);v.scrollIntoView({block:'nearest'})}
document.querySelectorAll('[data-t]').forEach(b=>b.addEventListener('click',e=>{if(e.target.closest('a'))return;jump(b.dataset.t)}));
// The clean/labelled switch keeps the time and the paused state.
function sw(src,btn){const t=v.currentTime,paused=v.paused;v.src=src;v.addEventListener('loadedmetadata',()=>{v.currentTime=t;if(!paused)v.play().catch(()=>{})},{once:true});
 document.querySelectorAll('.ver').forEach(b=>b.classList.remove('on'));btn.classList.add('on')}
document.querySelectorAll('.ver').forEach(b=>b.addEventListener('click',()=>sw(b.dataset.src,b)));
v.addEventListener('timeupdate',show);v.addEventListener('seeked',show);v.addEventListener('loadedmetadata',show);
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit", help="film-conform's edit-decisions JSON")
    ap.add_argument("--film", required=True, help="the clean cut, relative to --root (11-cut/out/<slug>-rough-vNN.mp4)")
    ap.add_argument("--labelled", help="the labelled cut (default <film>-labelled.<ext> if it exists)")
    ap.add_argument("--takes", help="film-takes 09-takes/takes.json")
    ap.add_argument("--verdicts", help="film-takes 09-takes/verdicts.json")
    ap.add_argument("--lip", help="film-takes lip table, 12-notes/lip-table-<ver>.json")
    ap.add_argument("--response", help="film-conform 12-notes/response-<ver>.json")
    ap.add_argument("--iterations", help="film-conform 12-notes/iterations.json")
    ap.add_argument("--reuse", help="film-conform reuse table, 12-notes/reuse-<ver>.json (check_edit.py --reuse-json)")
    ap.add_argument("--strips", help="folder of pool thumbnail strips named <id>.jpg (11-cut/out/pool)")
    ap.add_argument("--sheets", help="folder holding contact-*.jpg and persec-*.jpg (11-cut/out/<ver>)")
    ap.add_argument("--root", default=".", help="project root that --film, --labelled, --strips, --sheets and screenshot paths are relative to; the JSON files are read as given (default: .)")
    ap.add_argument("--title", help="page title (default: the edit's film and version)")
    ap.add_argument("--out", help="the page (default: 12-notes/pages/review-<version>.html under --root, or project.json paths.notes)")
    ap.add_argument("--check", action="store_true", help="validate and report; write nothing")
    a = ap.parse_args()

    edit = load(a.edit, "edit")
    if not isinstance(edit, dict) or not isinstance(edit.get("segments"), list) or not edit["segments"]:
        sys.exit("build_cut_review: the edit has no segments list")
    version = str(edit.get("version", "v?"))
    out = Path(a.out) if a.out else Path(a.root) / layout_rel(a.root, "notes", "12-notes") / "pages" / f"review-{version}.html"
    pg = Page(a.root, out)
    fails = []

    takes = (load(a.takes, "takes") or {}).get("takes", {})
    verdicts = (load(a.verdicts, "verdicts") or {}).get("takes", {})
    lip = load(a.lip, "lip table")
    resp = load(a.response, "response")
    iters = load(a.iterations, "iterations")
    reuse = load(a.reuse, "reuse")
    archive = edit.get("archive", {}) or {}
    # Index both project ids and filenames. Logs sometimes include an extension and sometimes omit it.
    allowed = {"USE", "PART", "ALT", "KEEP", "PARTIAL", "USABLE", "PASS"}
    blocked = set()
    decisions = {Path(name).stem: row for name, row in verdicts.items()}
    for name, row in takes.items():
        ids = {Path(name).stem}
        if row.get("file"):
            ids.add(Path(row["file"]).stem)
        if K.failed(row) or any(K.failed(decisions.get(i)) for i in ids):
            blocked.update(ids)
        verdict = decisions.get(Path(name).stem) or next((decisions[i] for i in ids if i in decisions), row)
        for i in ids:
            decisions.setdefault(i, verdict)
    blocked.update(i for i, row in decisions.items() if K.failed(row))

    def removed(name):
        return bool(name and Path(str(name)).stem in blocked)

    segs = edit["segments"]
    if not segs:
        fails.append("no segments")
    if K.failed(edit):
        fails.append("the selected cut is not kept")
    for s in segs:
        src = s.get("source") or {}
        if (K.failed(s) or K.failed(src) or any(removed(k) for k in take_keys(src))
                or K.failed(archive.get(src.get("archive")))):
            fails.append(f"segment {s.get('n', '?')} uses rejected material, resolve it in the edit")
        elif not a.verdicts and src.get("kind") in ("take", "freeze"):   # cut-review.md: an unjudged take stops the build
            if "pass --verdicts: the edit uses takes" not in fails:
                fails.append("pass --verdicts: the edit uses takes")
        elif a.verdicts and src.get("kind") in ("take", "freeze"):
            vd = next((decisions[k] for k in take_keys(src) if k in decisions), {})
            if str(vd.get("verdict", "")).upper() not in allowed:
                fails.append(f"segment {s.get('n', '?')} has no usable take verdict")
        for k in ("n", "in", "out", "source"):
            if k not in s:
                fails.append(f"segment {s.get('n', '?')}: no '{k}'")
    if fails:
        print("\n".join("FAIL " + f for f in fails))
        sys.exit(1)

    film = pg.href(a.film)
    if not film:
        fails.append(f"the film {a.film} is not on disk")
    lab_path = a.labelled
    if not lab_path:
        f = Path(a.film)
        guess = f.with_name(f.stem + "-labelled" + f.suffix)
        lab_path = str(guess) if pg.rooted(guess).exists() else None
    labelled = pg.href(lab_path) if lab_path else None

    title = a.title or f"{edit.get('film', 'Film')}: {edit.get('cut', 'cut')} {version}"
    total = edit.get("duration") or max(s["out"] for s in segs)
    kinds = {}
    for s in segs:
        kinds[s["source"].get("kind", "?")] = kinds.get(s["source"].get("kind", "?"), 0) + 1
    P = []  # page parts
    P.append(f"<h1>{E(title)}</h1><p>{len(segs)} segments ("
             + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items())) + f"); {mmss(total)}; "
             + (f"{edit['fps']} fps; " if edit.get("fps") else "")
             + (f"{edit['size'][0]}x{edit['size'][1]}; " if isinstance(edit.get("size"), list) else "")
             + f"export <code>{E(str(edit.get('export', 'not recorded')))}</code>. Nothing plays until you press play.</p>")

    # the player
    P.append("<div class='player'>")
    if film:
        P.append(f"<div><button class='ver on' data-src='{film}'>Clean</button>"
                 + (f"<button class='ver' data-src='{labelled}'>Labelled</button>" if labelled else "<small>no labelled cut on disk</small>")
                 + "<span id='now'></span> <small>the switch keeps the playhead</small></div>"
                 + f"<video id='v' controls playsinline preload='metadata' src='{film}'></video>")
    else:
        P.append(f"<p class='mut'>The film {E(a.film)} is not on disk.</p><video id='v' preload='none'></video>")
    # section buttons, in film order
    secs = []
    for s in segs:
        name = s.get("section") or ""
        if name and (not secs or secs[-1][0] != name):
            secs.append((name, s["in"]))
    P.append("<div>" + "".join(f"<button data-t='{t}'>{E(n)} <small>{mmss(t)}</small></button>" for n, t in secs) + "</div></div>")

    acts = edit.get("acts") or []
    if acts:
        P.append("<h2>Acts</h2><table><tr><th>act<th>from<th>to<th>what happens</tr>" + "".join(
            f"<tr class='jump' data-t='{x.get('in', 0)}'><td><b>{E(str(x.get('name', '')))}</b><td>{mmss(x.get('in', 0))}"
            f"<td>{mmss(x.get('out', 0))}<td>{E(str(x.get('what', '')))}</tr>" for x in acts) + "</table>")

    # the director's notes and the answers
    P.append("<h2 id='notes'>Your notes, and what happened</h2>")
    if resp:
        rows = resp.get("rows", [])
        P.append(f"<p class='mut'>Notes on {E(str(resp.get('answersNotesOn', '?')))}, answered in {E(str(resp.get('version', '?')))} "
                 f"({E(str(resp.get('written', 'date not recorded')))}). Status: FIXED, PARTLY FIXED, SEEN (a choice for you), OPEN (waiting where 'routed to' says).</p>")
        P.append("<div class='wide'><table><tr><th>note<th>where<th>You said<th>Answer<th>status<th>kind / routed to</tr>")
        for r in rows:
            st = str(r.get("status", "")).upper()
            cls = "ok" if st == "FIXED" else "mid" if st in ("PARTLY FIXED", "SEEN") else "bad"
            at = r.get("at") or {}
            where = ""
            t = None
            if at.get("time") not in (None, ""):
                try:
                    mm, ss = str(at["time"]).split(":")
                    t = int(mm) * 60 + float(ss)
                except ValueError:
                    t = None
            elif at.get("frame") is not None and edit.get("fps"):
                t = at["frame"] / float(edit["fps"])
            if t is not None:
                where += f"<button data-t='{t:.3f}'>{mmss(t)}</button>"
            if at.get("segment") is not None:
                where += f" #{E(str(at['segment']))}"
            if at.get("label"):
                where += f" {E(str(at['label']))}"
            shot = pg.href(r.get("screenshot"), need=False) if r.get("screenshot") else None
            if shot:
                where += f"<br><a href='{shot}'>screenshot</a>"
            corr = f"<br><small>corrects note {E(str(r['corrects']))}, {E(str(r.get('written', '')))}</small>" if r.get("corrects") else ""
            P.append(f"<tr class='{cls}'><td>{E(str(r.get('note', '')))}{corr}<td>{where}<td><i>{E(str(r.get('said', '')))}</i>"
                     f"<td>{E(str(r.get('changed', '')))}<br><small>checked: {E(str(r.get('checked', 'not recorded')))}</small>"
                     f"<td><b>{E(st)}</b><td>{E(str(r.get('kind', '')))}<br><small>{E(str(r.get('routedTo', '')))}</small></tr>")
        P.append("</table></div>")
        for key, head in (("notClean", "Not clean yet"), ("notChecked", "Not checked yet")):
            items = resp.get(key) or []
            if items:
                P.append(f"<h3>{head}</h3><ul>" + "".join(f"<li>{E(str(x))}</li>" for x in items) + "</ul>")
    else:
        P.append("<p class='mut'>No response file given (film-conform writes 12-notes/response-&lt;ver&gt;.json).</p>")

    # all segments
    P.append("<h2 id='segments'>All segments <small>(click a row to jump)</small></h2><div class='scroll wide'><table>"
             "<tr><th>#<th>at<th>source<th>layer<th>lyric<th>note<th>take verdict</tr>")
    for s in segs:
        src = s["source"]
        vd = next((decisions[k] for k in take_keys(src) if k in decisions), {})
        verdict = vd.get("verdict", "")
        cls = {"USE": "ok", "PART": "ok", "ALT": "mid", "FAIL": "bad"}.get(verdict, "")
        if src.get("kind") in ("slate", "black"):
            cls = "bad"
        layer = s.get("layer") or src.get("kind", "")
        P.append(f"<tr id='seg-{E(str(s['n']))}' class='jump {cls}' data-t='{s['in']}'><td>{E(str(s['n']))}<td>{mmss(s['in'])}"
                 f"<td>{E(source_id(src, archive))}<td>{E(str(layer))}<br><small>{E(str(s.get('section', '')))}</small>"
                 f"<td>{E(str(s.get('lyric', '')))}<td>{E(str(s.get('reason', s.get('note', ''))))}<td>{E(verdict)}</tr>")
    P.append("</table></div>")

    # history per shot
    P.append("<h2 id='history'>History per shot <small>(each version's take, still and code)</small></h2>")
    if iters and iters.get("builds"):
        builds = iters["builds"]
        hist = {}
        for b in builds:
            for g in b.get("segments", []):
                src = str(g.get("source", ""))
                if K.failed(b) or K.failed(g) or removed(g.get("file")) or removed(src) or any(removed(n) for n in take_names(src)):
                    continue
                if g.get("kind") in ("take", "freeze"):
                    # check_edit.py writes "<clip> t<take>", or the source's label when it has one: match on
                    # that text and on the file name's shot part, so a labelled take keeps its history.
                    keys = {src.rsplit(" t", 1)[0]}
                    if g.get("file"):
                        keys.add(shot_of(Path(g["file"]).stem))
                else:
                    keys = {src.split(" ")[0]}
                for key in keys:
                    hist.setdefault(key, []).append((b, g))
        current = []
        for s in segs:
            k = shot_key(s["source"])
            if k and k not in current:
                current.append(k)
        for k in current:
            rows = hist.get(k, [])
            versions = sorted({b.get("version") for b, _ in rows})
            stills = [g.get("stillSha256") for _, g in rows if g.get("stillSha256")]
            changes = len(set(stills))
            head = f"{E(k)} <small>{len(versions)} version(s)" + (f", {changes} distinct still(s)" if stills else "") + "</small>"
            body = "".join(
                f"<tr><td>{E(str(b.get('version', '')))}<td>{E(str(b.get('date', '')))}<td>#{E(str(g.get('n', '')))} {mmss(g.get('in', 0))}"
                f"<td>{E(str(g.get('source', '')))}<td>{E(str(g.get('codeVersion', '')))}"
                f"<td><code>{E(str(g.get('stillSha256', ''))[:12])}</code><td><code>{E(str(g.get('fileSha256', ''))[:12])}</code></tr>"
                for b, g in rows)
            P.append(f"<details><summary>{head}</summary><table><tr><th>version<th>date<th>segment<th>source<th>code"
                     f"<th>still SHA-256<th>file SHA-256</tr>{body or '<tr><td colspan=7>not in any recorded build</td></tr>'}</table></details>")
    else:
        P.append("<p class='mut'>No iterations file given (film-conform appends one build per version).</p>")

    # lip check
    P.append("<h2 id='lip'>Sung shots: lip check</h2>")
    if lip and lip.get("rows"):
        base = Path(a.lip).resolve().parent
        P.append(f"<p class='mut'>Cut {E(str(lip.get('cut', '?')))}, {E(str(lip.get('date', 'date not recorded')))}. "
                 "The verdict is given by eye on the mouth strip; the residual is kept for reference.</p>"
                 "<div class='wide'><table><tr><th>seg<th>master<th>line<th>take<th>speed<th>residual ms<th>verdict<th>note</tr>")
        for r in lip["rows"]:
            if K.failed(r) or removed(r.get("take")):
                continue
            v = str(r.get("verdict", "not judged"))
            cls = {"pass": "ok", "marginal": "mid"}.get(v, "bad")
            m = r.get("master") or [0, 0]
            strip = pg.href(r.get("strip"), base=base, need=False) if r.get("strip") else None
            P.append(f"<tr class='{cls}'><td>{E(str(r.get('segment', '')))}<td><button data-t='{m[0]}'>{mmss(m[0])}</button>-{mmss(m[1])}"
                     f"<td>{E(str(r.get('line', '')))}<td>{E(str(r.get('take', '')))}<td>{E(str(r.get('speed', '')))}"
                     f"<td>{E(str(r.get('residualMs', '')))}<td><b>{E(v)}</b>" + (f" <a href='{strip}'>strip</a>" if strip else "")
                     + f"<td>{E(str(r.get('note', '')))}</tr>")
        P.append("</table></div>")
    else:
        P.append("<p class='mut'>No lip table given (film-takes writes it for sung segments).</p>")

    # reuse
    P.append("<h2 id='reuse'>Reuse count <small>(rule: a file at most 3 times, a moment at most twice; red = over)</small></h2>")
    if reuse and reuse.get("reuse") is not None:
        rr = reuse["reuse"]
        over = [r for r in rr if r.get("uses", 0) > 3 or r.get("maxSameMoment", 0) > 2]
        P.append(f"<p class='mut'>{len(rr)} source files, {len(over)} over the rule.</p><table><tr><th>source file<th>uses<th>most on one moment<th>segments</tr>")
        for r in sorted(rr, key=lambda r: (-r.get("uses", 0), r.get("file", ""))):
            bad = r.get("uses", 0) > 3 or r.get("maxSameMoment", 0) > 2
            P.append(f"<tr class='{'bad' if bad else 'ok'}'><td>{E(str(r.get('file', '')))}<td>{r.get('uses', '')}<td>{r.get('maxSameMoment', '')}"
                     f"<td>{E(', '.join(str(x) for x in r.get('segments', [])))}</tr>")
        P.append("</table>")
    else:
        P.append("<p class='mut'>No reuse table given (film-conform: check_edit.py --reuse-json).</p>")

    # placeholders
    P.append("<h2 id='placeholders'>Placeholders and open slots</h2>")
    ph = [s for s in segs if s["source"].get("kind") in ("slate", "black") or s["source"].get("placeholder")]
    opens = edit.get("open") or {}
    if ph or opens:
        P.append("<table><tr><th>#<th>at<th>what stands there<th>waits for</tr>")
        for s in ph:
            src = s["source"]
            o = opens.get(src.get("open"), {}) if src.get("open") else {}
            P.append(f"<tr class='bad jump' data-t='{s['in']}'><td>{E(str(s['n']))}<td>{mmss(s['in'])}-{mmss(s['out'])}"
                     f"<td>{E(source_id(src, archive))}<td>{E(str(o.get('what') or s.get('reason', '')))}"
                     + (f"<br><small>{E(str(o.get('why', '')))}</small>" if o.get("why") else "") + "</tr>")
        P.append("</table>")
    else:
        P.append("<p class='mut'>None: every segment has its real source.</p>")

    # pool
    P.append("<h2 id='pool'>Kept clips</h2><p class='mut'>Say \"swap segment 23 for S040-t02\": the ids below. "
             "Green rows are in this cut.</p>")
    used = {}
    for s in segs:
        src = s["source"]
        f = src.get("file") or (archive.get(src.get("archive"), {}) or {}).get("file")
        if f:
            used.setdefault(Path(f).name, []).append(s["n"])
    pool = []
    for name, t in sorted(takes.items()):
        vd = decisions.get(Path(name).stem, t)
        if removed(name) or removed(t.get("file")) or str(vd.get("verdict", "")).upper() not in allowed:
            continue
        pool.append((name, "take", t.get("file", ""), t.get("seconds"), vd["verdict"],
                     vd.get("why", "")))
    for aid, x in sorted(archive.items()):
        if K.failed(x):
            continue
        pool.append((aid, "archive", x.get("file", ""), None, "", f"{x.get('what', '')} ({x.get('credit', 'credit not recorded')})"))
    seen = set()
    for s in segs:
        src = s["source"]
        if src.get("kind") == "code" and src.get("file") and src["file"] not in seen:
            seen.add(src["file"])
            pool.append((source_id(src, archive), "code", src["file"], None, "", ""))
    if pool:
        sdir = pg.rooted(a.strips) if a.strips else None
        P.append("<div class='pool wide'><table><tr><th>id<th>strip<th>verdict and what<th>in the cut</tr>")
        for pid, kind, f, sec, verdict, why in pool:
            u = used.get(Path(f).name, []) if f else []
            img = None
            if sdir:
                for cand in (f"{pid}.jpg", f"{Path(f).stem}.jpg" if f else ""):
                    if cand and (sdir / cand).exists():
                        img = pg.href(sdir / cand)
                        break
            P.append(f"<tr class='{'ok' if u else ''}'><td><b>{E(pid)}</b><br><small>{kind}" + (f" {sec} s" if sec else "") + "</small>"
                     f"<td>" + (f"<img loading='lazy' src='{img}' alt='{E(pid, quote=True)} strip'>" if img else "<small>no strip</small>")
                     + f"<td>{E(verdict)} <small>{E(why)}</small><td>" + ("seg " + ", ".join(str(x) for x in u) if u else "not used") + "</tr>")
        P.append("</table></div>")
    else:
        P.append("<p class='mut'>No takes file given and no archive or code sources in the edit.</p>")

    # sheets
    P.append("<h2 id='sheets'>Contact sheet (one frame per segment) and the film at one frame per second</h2>")
    if a.sheets and pg.rooted(a.sheets).is_dir():
        d = pg.rooted(a.sheets)
        contact = sorted(d.glob("contact-*.jpg"))
        persec = sorted(d.glob("persec-*.jpg"))
        P.append("<div class='sheets'>" + "".join(f"<a href='{pg.href(f)}'><img loading='lazy' src='{pg.href(f)}' alt='{E(f.name)}'></a>" for f in contact)
                 + ("<h3>One frame per second</h3>" if persec else "")
                 + "".join(f"<a href='{pg.href(f)}'><img loading='lazy' src='{pg.href(f)}' alt='{E(f.name)}'></a>" for f in persec) + "</div>")
        if not contact and not persec:
            P.append("<p class='mut'>The sheets folder holds no contact-*.jpg or persec-*.jpg yet (cut_sheets.py).</p>")
    else:
        P.append("<p class='mut'>No sheets folder given (cut_sheets.py makes both).</p>")

    seg_js = json.dumps([[s["n"], s["in"], s["out"], source_id(s["source"], archive)] for s in segs]).replace("</", "<\\/")
    content = "".join(P) + K.sources("Change the source files and rebuild the review.")
    content += f"<script type='application/json' id='segs'>{seg_js}</script>"
    page = K.page(title, content, store=out.stem, generated_by="build_cut_review.py",
                  styles=STYLE, script=SCRIPT)

    for m in pg.missing:
        fails.append(f"a linked file is not on disk: {m}")
    print(f"{out}: {len(segs)} segments, {len(pool)} pool items, {pg.links} local links checked"
          + (f", {len(resp.get('rows', []))} note rows" if resp else ""))
    if fails:
        print("\n".join("FAIL " + f for f in fails))
        sys.exit(1)
    if a.check:
        print("check passed; nothing written")
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, out)
    print(f"wrote {out} ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
