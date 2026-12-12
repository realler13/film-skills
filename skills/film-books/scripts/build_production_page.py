#!/usr/bin/env python3
"""Build PRODUCTION.html: the pre-production page the director approves from (film 7 made the shape).

    python3 build_production_page.py --master 01-song/media/master.wav \\
        --shot-list 06-production/pages/shot-list.html --generate-now 09-takes/generate-now.json
    python3 build_production_page.py --inputs 06-production/shot-inputs.json --catalog 06-production/catalog.json \\
        --master 01-song/media/master.wav --check

Run from the film root (the numbered folder standard of film-project, references/layout.md). Reads (never writes)
the project's data, all paths relative to --root (default: .); the defaults are the standard's homes, or the film's
own project.json "paths" where it maps the key:
  --inputs        film-project's 06-production/shot-inputs.json (the default): one row per shot (id, start, end, tc, setup, set, wall, place,
                  camera, action, cut, cast, looks, props, first, prompt, still {file, sha256}, stillTries,
                  pictureStatus, post, take {supplier, approach, outputs, retries, secondsPerOutput, ceiling,
                  promptFile, render, reuse})
  --catalog       06-production/catalog.json (the default): cast, looks, props, sets (walls, optional views {N,E,S,W: file} and
                  plan), graphics; flags pending, retired, neverAttach
  --generate-now  film-flow's / film-seedance's 09-takes/generate-now.json (optional): rendered as the "Generate now"
                  section; this page adds up the listed clips' ceilings for the total and computes nothing else
  --master        the master WAV (01-song/media/); each shot's timecode button seeks it without playing
  --shot-list     06-production/pages/shot-list.html, for links to the timed shot (optional)
  --out           the page; default 06-production/pages/PRODUCTION.html under --root

Sections, in order: Generate now (when given); sheets awaiting approval (catalog entries marked pending);
the model book (cast, looks, props, sets with their four wall views and plan, the graphics register); shot
cards in edit order (first frame or "first frame queued", timecode button, set and wall, the attachments in
the fixed order place, character sheets, look sheets, props, the take plan line, the video prompt with a copy
button, the post note, the still prompt and tries folded); the spaces section (#spaces: each set once, its
views and the shots that use it). A missing picture is shown as text, never as a broken link; a missing
prompt file, an unknown catalog id or a neverAttach sheet in a shot's attachments fails the build.

Nothing autoplays. Written to a .part file and renamed. Standard library only. Exit 0 written, 1 a check
failed, 2 bad input.
"""
import argparse
import html
import json
import os
import sys
from pathlib import Path

E = html.escape


def layout_rel(root, key, default):
    """A path of the film folder standard (film-project references/layout.md, templates/layout.json "paths"),
    relative to the film root, overridden by the film's own project.json "paths" when it maps that key."""
    try:
        paths = json.loads((Path(root) / "project.json").read_text(encoding="utf-8")).get("paths") or {}
    except (OSError, ValueError, AttributeError):
        paths = {}
    return paths.get(key, default)


def layout_path(root, key, default):
    return Path(root) / layout_rel(root, key, default)


def load(path, what):
    p = Path(path)
    if not p.is_file():
        print(f"build_production_page: {what} {path} not found", file=sys.stderr)
        sys.exit(2)
    data = json.loads(p.read_text(encoding="utf-8"))
    return data


class Links:
    def __init__(self, root, out):
        self.root = Path(root).resolve()
        self.outdir = Path(out).resolve().parent
        self.count = 0

    def href(self, path):
        if not path:
            return None
        p = (self.root / path).resolve()
        if not p.exists():
            return None
        self.count += 1
        return E(os.path.relpath(p, self.outdir), quote=True)


STYLE = """
:root{color-scheme:light dark;--bg:#f5f1e8;--card:#fffdf7;--ink:#201f1b;--dim:#594d3b;--line:#cbc1af;--acc:#204d42;--warn:#fff1c4;--nav:#202723;--navink:#fbefd1}
@media (prefers-color-scheme:dark){:root{--bg:#151714;--card:#1e211d;--ink:#eee8da;--dim:#b0a58f;--line:#3a3d35;--acc:#8fd3bd;--warn:#4a4020;--nav:#0c0e0c;--navink:#fbefd1}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
header,main{max-width:1440px;margin:auto;padding:0 16px}h1{font-size:clamp(2.2rem,6vw,4.4rem);line-height:1;margin:.5em 0 .2em}
nav{position:sticky;top:0;z-index:3;background:var(--nav);padding:6px 16px;display:flex;gap:14px;flex-wrap:wrap;align-items:center}
nav a{color:var(--navink);white-space:nowrap}nav audio{width:min(100%,420px);height:34px}
section,article{scroll-margin-top:90px}section{border-top:1px solid var(--line);padding:28px 0}a{color:var(--acc)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:18px}
article{background:var(--card);border:1px solid var(--line);align-self:start}article img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#0001}
.body{padding:10px 14px 14px;overflow-wrap:anywhere}.empty{aspect-ratio:16/9;display:flex;align-items:center;justify-content:center;color:var(--dim);background:#0001}
small,.dim{color:var(--dim)}.warn{background:var(--warn);padding:6px 8px}pre{white-space:pre-wrap;font-size:13px;background:#0001;padding:8px}
button{font:inherit;font-size:13px;cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:4px;padding:2px 8px}
.views{display:grid;grid-template-columns:repeat(2,1fr);gap:4px}.views figure{margin:0}.views figcaption{font-size:12px;color:var(--dim)}
table{border-collapse:collapse}th,td{text-align:left;border-bottom:1px solid var(--line);padding:.35em .7em;vertical-align:top}.big{font-size:2rem;font-weight:700}
"""

SCRIPT = """
document.querySelectorAll('.cue').forEach(b=>b.onclick=()=>{const a=document.getElementById('master');if(!a)return;a.pause();a.currentTime=(+b.dataset.frame+0.5)/(+a.dataset.fps)});
document.querySelectorAll('.copy').forEach(b=>b.onclick=async()=>{const el=document.getElementById(b.dataset.id);
 try{await navigator.clipboard.writeText(el.textContent);b.textContent='Copied'}catch(e){const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected: press Ctrl+C'}});
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inputs", help="shot-inputs.json (default: 06-production/shot-inputs.json, or project.json paths.shotInputs)")
    ap.add_argument("--catalog", help="catalog.json (default: 06-production/catalog.json, or project.json paths.catalog)")
    ap.add_argument("--master", required=True)
    ap.add_argument("--generate-now")
    ap.add_argument("--shot-list", help="the shot list page, 06-production/pages/shot-list.html (relative to --root)")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--title", default="Production review")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", help="default: <root>/06-production/pages/PRODUCTION.html (or project.json paths.productionPage)")
    ap.add_argument("--check", action="store_true", help="validate and report; write nothing")
    a = ap.parse_args()
    root = Path(a.root)
    if not a.inputs:
        a.inputs = layout_rel(root, "shotInputs", "06-production/shot-inputs.json")
    if not a.catalog:
        a.catalog = layout_rel(root, "catalog", "06-production/catalog.json")
    rows = load(root / a.inputs if not Path(a.inputs).is_absolute() else a.inputs, "inputs")
    rows = rows.get("shots", rows) if isinstance(rows, dict) else rows
    rows = [r for r in rows if isinstance(r, dict) and not r.get("_template")]
    cat = load(root / a.catalog if not Path(a.catalog).is_absolute() else a.catalog, "catalog")
    out = Path(a.out) if a.out else layout_path(root, "productionPage", "06-production/pages/PRODUCTION.html")
    L = Links(root, out)
    fails, warns = [], []

    entries = {}
    for kind in ("cast", "looks", "props", "sets"):
        for e in cat.get(kind, []) or []:
            if e.get("id") in entries:
                fails.append(f"catalog id {e['id']} appears twice")
            entries[e.get("id")] = dict(e, kind=kind)

    def sheet_tile(e, size=""):
        h = L.href(e.get("sheet"))
        flags = " · ".join(x for x in ("pending" if e.get("pending") else "", "measuring only, never attached" if e.get("neverAttach") else "") if x)
        pic = f"<a href='{h}'><img loading='lazy' src='{h}' alt='{E(e.get('name', e['id']), quote=True)}'></a>" if h else "<div class='empty'>sheet not made yet</div>"
        return (f"<article id='book-{E(e['id'])}'>{pic}<div class='body'><small>{E(e['id'])}{(' · ' + E(flags)) if flags else ''}</small>"
                f"<h3>{E(e.get('name', ''))}</h3><p class='dim'>{E(str(e.get('size', '')))}</p><details><summary>Description</summary>"
                f"<p>{E(str(e.get('description', '')))}</p>{('<p class=warn>' + E(e['note']) + '</p>') if e.get('note') else ''}</details>{size}</div></article>")

    P = []
    master = L.href(a.master)
    if not master:
        fails.append(f"the master {a.master} is not on disk")
    shot_list = L.href(a.shot_list) if a.shot_list else None
    if a.shot_list and not shot_list:
        fails.append(f"{a.shot_list} is not on disk")

    # Generate now
    gn_html = ""
    if a.generate_now:
        gn = load(root / a.generate_now, "generate-now")
        clips = gn.get("clips", [])
        ready = [c for c in clips if not c.get("wait")]
        waiting = [c for c in clips if c.get("wait")]
        total = sum(float(c.get("ceiling") or 0) for c in ready)
        b = gn.get("budget", {}) or {}
        cards = []
        for n, c in enumerate(ready + waiting, 1):
            fh = L.href(c.get("first"))
            lh = L.href(c.get("last")) if c.get("last") else None
            pic = f"<a href='{fh}'><img loading='lazy' src='{fh}' alt='{E(c['id'])} first frame'></a>" if fh else "<div class='empty'>first frame queued</div>"
            reason = " · ".join(x for x in (c.get("reason"), c.get("cites"), c.get("why")) if x)
            cards.append(f"<article id='now-{E(c['id'])}'>{pic}<div class='body'><small>{n} · {E(c['id'])}"
                         f"{' · WAITING for its start frame' if c.get('wait') else ''}{' · STALE: the still changed since the prompt' if c.get('stale') else ''}</small>"
                         f"<h3>{E(str(c.get('title', '')))}</h3><p><b>{E(str(c.get('settings', '')))}</b></p><p>{E(str(c.get('budgetLine', '')))}</p>"
                         + (f"<p class='warn'>{E(reason)}</p>" if reason else "")
                         + (f"<p><a href='{lh}'>last frame</a></p>" if lh else "")
                         + f"<button class='copy' data-id='np-{E(c['id'])}'>Copy prompt</button><pre id='np-{E(c['id'])}'>{E(str(c.get('prompt', '')))}</pre>"
                         f"<p><small>Save as: {E(', '.join(c.get('saveAs', [])))}</small></p>"
                         + (f"<p><small>Use from: {E(str(c['useFrom']))}</small></p>" if c.get("useFrom") else "")
                         + ("<details><summary>Take checks</summary><ul>" + "".join(f"<li>{E(str(x))}</li>" for x in c.get("checks", [])) + "</ul></details>" if c.get("checks") else "")
                         + "</div></article>")
        gn_html = (f"<section id='generate-now'><h2>Generate now</h2><p class='dim'>From <code>{E(Path(a.generate_now).name)}</code>, built "
                   f"{E(str(gn.get('built', 'not recorded')))}" + (f" from the regeneration list {E(str(gn['regen']))}" if gn.get("regen") else "")
                   + ". Only clips whose first frame passed and that have no take yet, or that a regeneration list names.</p>"
                   f"<p><span class='big'>{total:g} credits</span> for the {len(ready)} clip(s) that can run now (the sum of their ceilings as the take plan gives them); "
                   f"{len(waiting)} wait for a start frame. Plan: first pass {E(str((b.get('firstPass') or {}).get('credits', '?')))} credits, with retries "
                   f"{E(str((b.get('withRetries') or {}).get('credits', '?')))}" + (f", rates read {E(str(b['rateDate']))}" if b.get("rateDate") else "")
                   + ". Nothing is spent without the director's yes.</p><div class='grid'>" + "".join(cards) + "</div></section>")

    # approval block
    pend = [e for e in entries.values() if e.get("pending") and not e.get("retired")]
    P.append(f"<section id='approve'><h2>Sheets awaiting approval <small>{len(pend)}</small></h2>"
             + ("<div class='grid'>" + "".join(sheet_tile(e) for e in pend) + "</div>" if pend else "<p class='dim'>None.</p>") + "</section>")

    # model book
    for kind, head in (("cast", "Cast sheets"), ("looks", "Look sheets"), ("props", "Prop sheets")):
        items = [e for e in cat.get(kind, []) or [] if not e.get("retired")]
        if items:
            P.append(f"<section id='book-{kind}'><h2>{head} <small>{len(items)}</small></h2><div class='grid'>"
                     + "".join(sheet_tile(entries[e["id"]]) for e in items) + "</div></section>")
    sets = [e for e in cat.get("sets", []) or [] if not e.get("retired")]
    space = []
    for s in sets:
        views = s.get("views") or {}
        walls = s.get("walls") or {}
        vh = []
        for w in ("N", "E", "S", "W"):
            h = L.href(views.get(w))
            img = (f"<a href='{h}'><img loading='lazy' src='{h}' alt='{E(s['id'])} looking {w}'></a>" if h
                   else f"<div class='empty'>{w} view not made</div>")
            vh.append(f"<figure>{img}<figcaption><b>{w}</b> {E(str(walls.get(w, 'not written')))}</figcaption></figure>")
        missing_walls = [w for w in "NESW" if w not in walls]
        if missing_walls:
            warns.append(f"set {s['id']}: no wall text for {''.join(missing_walls)}")
        plan = L.href(s.get("plan"))
        shots = " ".join(f"<a href='#shot-{E(x)}'>{E(x)}</a>" for x in s.get("shots", []))
        space.append(f"<article id='set-{E(s['id'])}'><div class='body'><small>{E(s['id'])} · {E(str(s.get('size', '')))}</small><h3>{E(s.get('name', ''))}</h3>"
                     f"<p>{E(str(s.get('description', '')))}</p></div><div class='views'>{''.join(vh)}</div>"
                     + (f"<p class='body'><a href='{plan}'>floor plan</a></p>" if plan else "")
                     + (f"<p class='body'><a href='{L.href(s.get('sheet'))}'>set sheet</a></p>" if L.href(s.get("sheet")) else "")
                     + f"<p class='body'>Shots: {shots or 'none yet'}</p></article>")
    if sets:
        P.append(f"<section id='spaces'><h2>Sets and spaces <small>{len(sets)} sets, four views each</small></h2><div class='grid'>{''.join(space)}</div></section>")
    gr = cat.get("graphics") or []
    if gr:
        P.append("<section id='graphics'><h2>Graphics register</h2><table><tr><th>id<th>what is drawn in post<th>placement</tr>"
                 + "".join(f"<tr><td>{E(str(g.get('id', '')))}<td>{E(str(g.get('name', '')))}<td>{E(str(g.get('placement', '')))}</tr>" for g in gr) + "</table></section>")

    # shot cards
    cards = []
    for r in rows:
        sid = str(r.get("id"))
        still = r.get("still")
        sfile = still.get("file") if isinstance(still, dict) else still
        sh = L.href(sfile)
        pic = f"<a href='{sh}'><img loading='lazy' src='{sh}' alt='{E(sid)} first frame'></a>" if sh else "<div class='empty'>first frame queued</div>"
        attach = []
        for key in ("set", "cast", "looks", "props"):
            ids = r.get(key) or []
            ids = [ids] if isinstance(ids, str) else ids
            for i in ids:
                e = entries.get(i)
                if not e:
                    fails.append(f"{sid}: {key} id {i} is not in the catalog")
                    continue
                if e.get("neverAttach"):
                    fails.append(f"{sid}: {i} is a measuring sheet (neverAttach) and cannot be an attachment")
                h = L.href(e.get("sheet"))
                anchor = f"#set-{E(i)}" if key == "set" else f"#book-{E(i)}"
                attach.append(f"<a href='{anchor}'>{E(i)}</a>" + ("" if h else " <small>(not made)</small>"))
        t = r.get("take") or {}
        if not t:
            take = "take plan: not written yet"
        elif t.get("approach") in ("local-edit", "local") or t.get("supplier") == "local":
            take = "Local edit · 0 paid tries"
        elif t.get("approach") == "reuse":
            take = f"Reuse of {t.get('reuse', 'an existing clip')} · 0 tries"
        elif t.get("approach") == "code" or t.get("supplier") == "code":
            take = f"Code · 0 credits · render: {t.get('render', 'not recorded')}"
        else:
            take = (f"{t.get('supplier', '?')} · {t.get('approach', '?')} · {t.get('outputs', '?')} x {t.get('secondsPerOutput', '?')} s"
                    + (f" + {t['retries']} retry" if t.get("retries") else "") + (f" · ceiling {t['ceiling']} credits" if t.get("ceiling") is not None else ""))
        prompt = ""
        if t.get("promptFile"):
            pf = root / t["promptFile"]
            if pf.is_file():
                prompt = (f"<button class='copy' data-id='vp-{E(sid)}'>Copy video prompt</button><pre id='vp-{E(sid)}'>"
                          f"{E(pf.read_text(encoding='utf-8').strip())}</pre>")
            else:
                fails.append(f"{sid}: prompt file {t['promptFile']} is not on disk")
        start = r.get("start", 0)
        end = r.get("end", start)
        try:
            dur = f"{(int(end) - int(start)) / a.fps:.2f} s"
        except (TypeError, ValueError):
            dur = ""
        sl = f" · <a href='{shot_list}#{E(sid)}'>timed shot</a>" if shot_list else ""
        cards.append(f"<article id='shot-{E(sid)}'>{pic}<div class='body'><small>{E(sid)} · <button class='cue' data-frame='{E(str(start))}'>"
                     f"{E(str(r.get('tc', start)))}</button> · {dur} · {E(str(r.get('setup', '')))}{sl}</small>"
                     f"<h3>{E(str(r.get('place', '')))}</h3><p>{E(str(r.get('action', '')))}</p>"
                     f"<p><small>{E(str(r.get('pictureStatus', '')))} · still tries {E(str(r.get('stillTries', 0)))}</small></p>"
                     f"<p>Set {E(str(r.get('set', '')))} wall {E(str(r.get('wall', '')))} · attachments in order: {' · '.join(attach) or 'none'}</p>"
                     f"<p><b>{E(take)}</b></p><details><summary>Video prompt and post</summary>{prompt or '<p class=dim>no prompt file yet</p>'}"
                     f"<h4>In post</h4><p>{E(str(r.get('post', '')))}</p><p class='dim'>Frames {E(str(start))} to {E(str(end))} (exclusive). {E(str(r.get('cut', '')))}</p>"
                     f"<details><summary>Still prompt</summary><p>{E(str(r.get('first', '')))}</p><pre>{E(str(r.get('prompt', '')))}</pre></details></details></div></article>")
    P.append(f"<section id='shots'><h2>Shots <small>{len(rows)} in edit order</small></h2><div class='grid'>{''.join(cards)}</div></section>")

    nav = ("<nav>" + (f"<audio id='master' controls preload='metadata' data-fps='{a.fps:g}' src='{master}'></audio>" if master else "")
           + ("<a href='#generate-now'>Generate now</a>" if gn_html else "") + "<a href='#approve'>Approve</a><a href='#book-cast'>Cast</a>"
           "<a href='#book-props'>Props</a><a href='#spaces'>Sets</a><a href='#graphics'>Graphics</a><a href='#shots'>Shots</a>"
           + (f"<a href='{shot_list}'>Timed shot list</a>" if shot_list else "") + "</nav>")
    page = (f"<!doctype html>\n<!-- generated by film-books scripts/build_production_page.py from shot-inputs.json and catalog.json; do not edit -->\n<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{E(a.title)}</title><style>{STYLE}</style></head><body><header><h1>{E(a.title)}</h1><p class='dim'>Generated by film-books "
            "build_production_page.py from shot-inputs.json and catalog.json. Never edit this page: change the data and build again. "
            "Nothing plays until you press play.</p></header>" + nav + "<main>" + gn_html + "".join(P) + f"</main><script>{SCRIPT}</script></body></html>")
    # nav anchors that have no section are dropped rather than left broken
    for sec in ("book-cast", "book-props", "spaces", "graphics"):
        if f"id='{sec}'" not in page:
            page = page.replace(f"<a href='#{sec}'>", "<a hidden href='#'>", 1)
    print(f"{out}: {len(rows)} shots, {len(entries)} catalog entries, {len(pend)} awaiting approval, {L.count} local links")
    for w in warns:
        print("WARN " + w)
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
