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
                  section. Count runnable ceilings by supplier and unit. Keep blocked prompts out of HTML.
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
import hashlib
import html
import json
import os
import sys
sys.dont_write_bytecode = True   # importing pagekit must not leave __pycache__ in the skill folder
from pathlib import Path

import pagekit as K

E = html.escape



def gone(r):
    """Dropped from the film (not merely waiting for a repair)."""
    if not isinstance(r, dict):
        return False
    if any(r.get(k) for k in ("rejected", "superseded", "retired", "dropped")):
        return True
    return str(r.get("status") or r.get("state") or "").strip().lower() in {"dropped", "retired", "superseded", "cut", "rejected"}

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
        if not p.is_file():
            return None
        self.count += 1
        return E(os.path.relpath(p, self.outdir), quote=True)


STYLE = """
nav{position:sticky;top:0;z-index:3;background:var(--card);padding:6px 16px;display:flex;gap:14px;flex-wrap:wrap;align-items:center}
nav a{color:var(--accent);white-space:nowrap}nav audio{width:min(100%,420px);height:34px}
section,article{scroll-margin-top:90px}section{border-top:1px solid var(--line);padding:28px 0}a{color:var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:18px}
article{background:var(--card);border:1px solid var(--line);align-self:start}.grid article img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#0001}
.body{padding:10px 14px 14px;overflow-wrap:anywhere}.empty{aspect-ratio:16/9;display:flex;align-items:center;justify-content:center;color:var(--mute);background:#0001}
small,.dim{color:var(--mute)}.warn{background:var(--chip);padding:6px 8px}pre{white-space:pre-wrap;font-size:13px;background:#0001;padding:8px}
button{font:inherit;font-size:13px;cursor:pointer;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:4px;padding:2px 8px}
.views{display:grid;grid-template-columns:repeat(2,1fr);gap:4px}.views figure{margin:0}.views figcaption{font-size:12px;color:var(--mute)}
table{border-collapse:collapse}th,td{text-align:left;border-bottom:1px solid var(--line);padding:.35em .7em;vertical-align:top}.big{font-size:2rem;font-weight:700}
"""

SCRIPT = """
document.querySelectorAll('.cue').forEach(b=>b.onclick=()=>{const a=document.getElementById('master');if(!a)return;a.pause();a.currentTime=(+b.dataset.frame+0.5)/(+a.dataset.fps)});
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
    # A shot leaves the page only when it is dropped from the film. A still or take marked FIX or REDO is a repair in
    # progress: the shot stays and says so (preproduction-pages.md); K.failed() alone would have hidden it.
    excluded = {str(r.get("id")) for r in rows if gone(r)}
    rows = [r for r in rows if str(r.get("id")) not in excluded]
    shot_ids = {str(r.get("id")) for r in rows}
    def in_repair(r):   # a FIX or REDO verdict on the shot, its still or its take (take-plan.md: "on the shot or take")
        t = r.get("take") if isinstance(r.get("take"), dict) else {}
        return K.failed(r) or K.failed(r.get("still")) or K.failed({"stillVerdict": t.get("stillVerdict")})
    repairing = {str(r.get("id")) for r in rows if in_repair(r)}   # FIX or REDO: Later
    GO = {"GO", "PASS", "APPROVE", "APPROVED"}
    def unapproved(r):   # a stillVerdict on the shot or its take that is not yet GO (PENDING, AWAITING REPAIR...)
        t = r.get("take") if isinstance(r.get("take"), dict) else {}
        return any(v and str(v).upper() not in GO for v in (r.get("stillVerdict"), t.get("stillVerdict")))
    pending = {str(r.get("id")) for r in rows if unapproved(r)}   # no runnable video prompt yet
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
        if h and e.get("pending"):
            size += K.choice("sheet-" + e["id"], "Approve this sheet?", ["Approve", "Revise", "Hold"], "Approve")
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

    # Recheck every named input. A queue written yesterday can outlive a replacement still.
    gn_html = ""
    blocked = set()
    if a.generate_now:
        gn = load(root / a.generate_now, "generate-now")
        first = gn.get("runFirst") or []
        blocked.update(str(c["id"]) for c in gn.get("waiting", []))
        blocked.update(str(c["id"]) for c in gn.get("clips", []) if gone(c))
        clips = [c for c in gn.get("clips", []) if not gone(c) and c["id"] not in excluded]   # FIX and REDO go to Later
        clips.sort(key=lambda c: first.index(c["id"]) if c["id"] in first else len(first))
        cards, later, totals = [], [], {}
        for c in clips:
            sid = c["id"]
            if c.get("approach") == "elements":
                paths = c.get("inputs") or []
            else:
                paths = [x for x in (c.get("first"), c.get("last")) if x] + (c.get("inputs") or [])
            paths = list(dict.fromkeys(paths))
            missing = [str(x) for x in paths if not (root / x).is_file()]
            if not paths:
                missing.append("source images")
            if c.get("firstSha256") and c.get("first") and not missing:
                if hashlib.sha256((root / c["first"]).read_bytes()).hexdigest() != c["firstSha256"]:
                    missing.append("prompt for the revised still")
            if c.get("wait") or c.get("stale") or c.get("problems") or c.get("missing"):
                missing.append("updated take plan")
            if sid in repairing or sid in pending or K.failed(c) or str(c.get("stillVerdict") or "GO").upper() not in GO:
                missing.append("approved still")
            if not c.get("prompt"):
                missing.append("prompt")
            if not c.get("saveAs") and not c.get("pack"):
                missing.append("save name")
            supplier = c.get("supplier") or "Flow"
            unit = c.get("unit") or "credits"
            if c.get("paid") and c.get("ceiling") is None:
                missing.append("confirmed ceiling")
            if missing:
                later.append({"id": sid, "needs": missing})
                blocked.add(sid)
                continue
            if c.get("ceiling") is not None:
                key = (supplier, unit)
                totals[key] = totals.get(key, 0) + float(c["ceiling"])
            refs = [{"src": html.unescape(L.href(x)), "label": x, "copy": x} for x in paths]
            notes = [str(c[k]) for k in ("budgetLine", "reason", "cites", "why", "post") if c.get(k)]
            if c.get("useFrom") is not None and c.get("useFrom") != "":
                notes.append("Use from " + str(c["useFrom"]))
            if c.get("pack"):
                notes.append("Use the supplier pack for the ordered uploads (downloads keep the supplier's names): " + c["pack"])
            names = c.get("saveAs") or []
            names = [names] if isinstance(names, str) else names
            if c.get("rawDir") and not c.get("renameOnSave"):   # make_flow_cards.py: downloads keep Flow's names
                notes.append(f"Downloads: keep Flow's names in {c['rawDir']}; ingest links them as {', '.join(names)}")
                names = []
            extra = "".join(f'<p>Save as <code>{E(n)}</code> {K.copy_button(n, "Copy name")}</p>' for n in names[1:])
            if c.get("checks"):
                extra += "<details><summary>Take checks</summary><ul>" + "".join(
                    f"<li>{E(str(x))}</li>" for x in c["checks"]) + "</ul></details>"
            cards.append(K.card(sid, c.get("title", ""), refs=refs, prompt=c["prompt"],
                                settings=c.get("settings") or f"{supplier} · {c.get('model', '')} · {c.get('seconds', '?')} s",
                                save_as=names[0] if names else None, notes=notes, extra_html=extra,
                                tags=[("run first", "first")] if sid in first else []))
        budget = gn.get("budget") or {}
        ceiling = " · ".join(f"{E(supplier)} {total:g} {E(unit)}" for (supplier, unit), total in totals.items())
        plan = " · ".join(f"{label} {E(str(budget[k]['credits']))} credits" for k, label in
                          (("firstPass", "first pass"), ("withRetries", "including retries"))
                          if isinstance(budget.get(k), dict) and budget[k].get("credits") is not None)
        if budget.get("rateDate"):
            plan += " · rates read " + E(str(budget["rateDate"]))
        gn_html = (f"<section id='generate-now'><h2>Generate now</h2><p>{len(cards)} runnable · {len(later)} waiting"
                   + (f" · ceiling {ceiling}" if ceiling else "") + ". Confirm spend separately before running.</p>"
                   + (f"<details><summary>Source plan</summary>{plan}</details>" if plan else "")
                   + (K.tick_bar("made") if cards else "") + "".join(cards)
                   + K.later(later, lambda c: c["needs"]) + "</section>")

    # approval block
    pend = [e for e in entries.values() if e.get("pending") and not K.failed(e) and L.href(e.get("sheet"))]
    P.append(f"<section id='approve'><h2>Sheets awaiting approval <small>{len(pend)}</small></h2>"
             + ("<div class='grid'>" + "".join(sheet_tile(e) for e in pend) + "</div>" if pend else "<p class='dim'>None.</p>") + "</section>")

    # model book
    for kind, head in (("cast", "Cast sheets"), ("looks", "Look sheets"), ("props", "Prop sheets")):
        # unmade sheets stay listed ("sheet not made yet"): the book is the plan, not only what exists
        items = [e for e in cat.get(kind, []) or [] if not K.failed(e) and not (e.get("pending") and L.href(e.get("sheet")))]
        if items:
            P.append(f"<section id='book-{kind}'><h2>{head} <small>{len(items)}</small></h2><div class='grid'>"
                     + "".join(sheet_tile(entries[e["id"]]) for e in items) + "</div></section>")
    sets = [e for e in cat.get("sets", []) or [] if not K.failed(e)]
    space = []
    wall_pat = layout_rel(root, "wallPattern", "07-sheets/out/walls/{id}-{d}.webp")
    for s in sets:
        views = s.get("wallViews") or s.get("views") or {}   # the catalog's key; "views" in older catalogs
        walls = s.get("walls") or {}
        vh = []
        for w in ("N", "E", "S", "W"):
            h = L.href(views.get(w) or wall_pat.format(id=s["id"], d=w))
            img = (f"<a href='{h}'><img loading='lazy' src='{h}' alt='{E(s['id'])} looking {w}'></a>" if h
                   else f"<div class='empty'>{w} view not made</div>")
            vh.append(f"<figure>{img}<figcaption><b>{w}</b> {E(str(walls.get(w, 'not written')))}</figcaption></figure>")
        missing_walls = [w for w in "NESW" if w not in walls]
        if missing_walls:
            warns.append(f"set {s['id']}: no wall text for {''.join(missing_walls)}")
        plan = L.href(s.get("plan"))
        shots = " ".join(f"<a href='#shot-{E(x)}'>{E(x)}</a>" for x in s.get("shots", []) if str(x) in shot_ids)
        space.append(f"<article id='set-{E(s['id'])}'><div class='body'><small>{E(s['id'])} · {E(str(s.get('size', '')))}</small><h3>{E(s.get('name', ''))}</h3>"
                     f"<p>{E(str(s.get('description', '')))}</p></div><div class='views'>{''.join(vh)}</div>"
                     + (f"<p class='body'><a href='{plan}'>floor plan</a></p>" if plan else "")
                     + (f"<p class='body'><a href='{L.href(s.get('sheet'))}'>set sheet</a></p>" if L.href(s.get("sheet")) else "")
                     + f"<p class='body'>Shots: {shots or 'none yet'}</p></article>")
    if sets:
        P.append(f"<section id='spaces'><h2>Sets and spaces <small>{len(sets)} sets, four views each</small></h2><div class='grid'>{''.join(space)}</div></section>")
    gr = [g for g in cat.get("graphics") or [] if not K.failed(g)]
    if gr:
        P.append("<section id='graphics'><h2>Graphics register</h2><table><tr><th>id<th>what is drawn in post<th>placement</tr>"
                 + "".join(f"<tr><td>{E(str(g.get('id', '')))}<td>{E(str(g.get('name', '')))}<td>{E(str(g.get('placement', '')))}</tr>" for g in gr) + "</table></section>")

    # shot cards
    cards = []
    for r in rows:
        sid = str(r.get("id"))
        still = r.get("still")
        sfile = still.get("file") if isinstance(still, dict) else still
        repair = in_repair(r)   # a FIX or REDO still is said in words, never shown as current
        sh = None if repair else L.href(sfile)
        pic = ("<div class='empty'>first frame under repair</div>" if repair else
               f"<a href='{sh}'><img loading='lazy' src='{sh}' alt='{E(sid)} first frame'></a>" if sh else "<div class='empty'>first frame queued</div>")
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
                if K.failed(e):
                    fails.append(f"{sid}: replace the unavailable catalog attachment")
                    continue
                h = L.href(e.get("sheet"))
                anchor = f"#set-{E(i)}" if key == "set" else f"#book-{E(i)}"
                if h or key == "set":
                    attach.append(f"<a href='{anchor}'>{E(i)}</a>")
                else:
                    attach.append(f"{E(i)} <small>(pending)</small>")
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
                    + (f" + {t['retries']} retry" if t.get("retries") else "") + (f" · ceiling {t['ceiling']} {t.get('unit', 'credits')}" if t.get("ceiling") is not None else ""))
        prompt = ""
        if t.get("promptFile"):
            pf = root / t["promptFile"]
            if not pf.is_file():
                fails.append(f"{sid}: prompt file {t['promptFile']} is not on disk")
            elif (sid not in blocked and sid not in pending and not repair and not (t.get("stale") or t.get("wait") or t.get("problems"))
                  and (sh or t.get("approach") == "elements")):
                prompt = (f"<button class='cp' data-target='vp-{E(sid)}'>Copy video prompt</button><pre id='vp-{E(sid)}'>"
                          f"{E(pf.read_text(encoding='utf-8').strip())}</pre>")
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
                     f"<p><b>{E(take)}</b></p><details><summary>Video prompt and post</summary>{prompt or '<p class=dim>no runnable prompt</p>'}"
                     f"<h4>In post</h4><p>{E(str(r.get('post', '')))}</p><p class='dim'>Frames {E(str(start))} to {E(str(end))} (exclusive). {E(str(r.get('cut', '')))}</p>"
                     f"<details><summary>Still prompt</summary><p>{E(str(r.get('first', '')))}</p><pre>{E(str(r.get('prompt', '')))}</pre></details></details></div></article>")
    P.append(f"<section id='shots'><h2>Shots <small>{len(rows)} in edit order</small></h2><div class='grid'>{''.join(cards)}</div></section>")

    nav = ("<nav>" + (f"<audio id='master' controls preload='metadata' data-fps='{a.fps:g}' src='{master}'></audio>" if master else "")
           + ("<a href='#generate-now'>Generate now</a>" if gn_html else "") + "<a href='#approve'>Approve</a><a href='#book-cast'>Cast</a>"
           "<a href='#book-looks'>Looks</a><a href='#book-props'>Props</a><a href='#spaces'>Sets</a><a href='#graphics'>Graphics</a><a href='#shots'>Shots</a>"
           + (f"<a href='{shot_list}'>Timed shot list</a>" if shot_list else "") + "</nav>")
    project = (load(root / "project.json", "project").get("slug") if (root / "project.json").is_file() else None) or a.title
    bar = K.decision_bar(project=project, page=out.name, checkpoint="sheet-approval",
                         built=K.stamp()) if pend else None
    intro = K.header("Production", a.title, f"{len(pend)} sheets need a decision. Review the plan before spending.")
    page = K.page(a.title, intro + nav + gn_html + "".join(P), store=f"{project}:{out.name}",
                  generated_by="build_production_page.py", styles=STYLE, script=SCRIPT, decisions=bar)
    # nav anchors that have no section are dropped rather than left broken
    for sec in ("book-cast", "book-looks", "book-props", "spaces", "graphics"):
        if f"id='{sec}'" not in page:
            start = page.index(f"<a href='#{sec}'>")
            page = page[:start] + page[page.index("</a>", start) + 4:]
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
