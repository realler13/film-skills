#!/usr/bin/env python3
"""make_launch_page: one local page for a batch of videos, with players and copy buttons.

  python3 make_launch_page.py launch.json [--out index.html] [--check]

Keep launch.json in the stage's pages/ folder (14-shorts/pages/ for a set of Shorts, 13-final/pages/ for the
film), so the default output, index.html beside it, lands where the project layout allows a page.

launch.json (see ../templates/launch.json.tmpl): a title, a note, a posting schedule, and one entry per video with
its file, cover, title, description (hashtags on its last line), optional tags, and "superseded": true for an
earlier version. A text can be inline ("title", "description", "tags") or a file beside launch.json ("titleFile",
"descriptionFile", "tagsFile"). When a title file holds numbered options ("1. Title"), the first is used and the
others are listed.

The page: the schedule at the top; a card per video with a player that never autoplays (preload="none", the cover
as its poster), the cover, and copy buttons for the title (with its count against the limit), the description, the
hashtags alone, the tags, and "copy all"; superseded versions collapsed at the bottom. One self-contained file: no
network requests, relative links, light and dark by the system setting.

--check validates and writes nothing. Both modes fail (exit 1) when: a video or cover file is missing; a title,
description or tags text is over its limit ("limits" in the data; defaults 100, 5,000, 500); a word listed in
"forbid" (a placeholder such as [LINK]) is left in a text of a video that is not superseded; a text holds a
home-folder path; two entries share an id.

The page is written beside its final name and renamed into place. Standard library only.
"""
import argparse, html, json, os, pathlib, re, sys

CSS = """:root{--bg:#f6f4f0;--fg:#1d1f23;--dim:#5f646b;--line:#ddd8cf;--card:#fff;--acc:#b5532a;--ok:#2f8a5e}
@media (prefers-color-scheme: dark){:root{--bg:#0f1115;--fg:#e8e6e1;--dim:#9aa0a6;--line:#2a2f38;--card:#171a21;--acc:#d97757;--ok:#5fb58a}}
*{box-sizing:border-box}body{margin:0 auto;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;padding:0 16px 80px;max-width:1100px}
header{padding:18px 0;border-bottom:1px solid var(--line)}h1{font-size:20px;margin:0 0 4px}.sub,.n,.path{color:var(--dim);font-size:13px}
table{border-collapse:collapse;margin:10px 0 0;font-size:14px}td,th{border:1px solid var(--line);padding:5px 10px;text-align:left}
section{padding:18px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:minmax(0,340px) minmax(0,1fr);gap:18px}
@media (max-width:820px){section{grid-template-columns:1fr}}
.kind{color:var(--acc);font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase}h2{font-size:17px;margin:2px 0 8px}
video,img.cover{width:100%;border-radius:8px;display:block;background:#000}img.cover{margin-top:8px}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}
button{font:600 12px system-ui;padding:5px 11px;border-radius:6px;border:1px solid var(--line);background:transparent;color:var(--fg);cursor:pointer}
button.ok{border-color:var(--ok);color:var(--ok)}.over{color:#c0392b;font-weight:700}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);border:1px solid var(--line);padding:10px;border-radius:6px;font:13px/1.5 system-ui;margin:6px 0;max-height:22em;overflow:auto}
details{margin-top:24px}summary{cursor:pointer;color:var(--dim);font-weight:600}details section{opacity:.75}"""
JS = """document.querySelectorAll('button[data-t]').forEach(b=>b.onclick=()=>navigator.clipboard.writeText(b.dataset.t).then(()=>{b.classList.add('ok');const o=b.textContent;b.textContent='Copied';setTimeout(()=>{b.classList.remove('ok');b.textContent=o},1200)}));"""
HOME = re.compile(r"/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+")


def text_of(v, key, root, problems):
    if key in v:
        return str(v[key])
    f = v.get(key + "File")
    if not f:
        return ""
    p = root / f
    if not p.is_file():
        problems.append(f"{v.get('id', '?')}: {key}File not found: {f}")
        return ""
    return p.read_text(encoding="utf-8").rstrip("\n")


def load(path):
    root = path.parent
    data = json.loads(path.read_text(encoding="utf-8"))
    problems, seen, videos = [], set(), []
    limits = {"title": 100, "description": 5000, "tags": 500, **data.get("limits", {})}
    forbid = [w.lower() for w in data.get("forbid", []) if w.strip()]
    for v in data.get("videos", []):
        vid = v.get("id") or "?"
        if vid in seen:
            problems.append(f"{vid}: the id is used twice")
        seen.add(vid)
        raw_title = text_of(v, "title", root, problems)
        options = [m.group(1).strip() for m in re.finditer(r"^\d+\. (.+)$", raw_title, re.M)]
        title = options[0] if options else raw_title.strip()
        desc = text_of(v, "description", root, problems)
        tags = text_of(v, "tags", root, problems).strip()
        for key in ("file", "cover"):
            if v.get(key) and not (root / v[key]).is_file():
                problems.append(f"{vid}: {key} not found: {v[key]}")
        if not v.get("file"):
            problems.append(f"{vid}: no file")
        if not title:
            problems.append(f"{vid}: no title")
        for name, text in (("title", title), ("description", desc), ("tags", tags)):
            if len(text) > limits[name] or (name == "title" and len(text) >= limits[name]):
                problems.append(f"{vid}: {name} is {len(text):,} characters (limit {limits[name]:,})")
            if HOME.search(text):
                problems.append(f"{vid}: {name} holds a home-folder path")
            if not v.get("superseded"):
                for w in forbid:
                    if w in text.lower():
                        problems.append(f"{vid}: {name} still contains {w!r}")
        lines = desc.splitlines()
        hashtags = lines[-1] if lines and all(w.startswith("#") for w in lines[-1].split()) and lines[-1].strip() else ""
        videos.append({**v, "id": vid, "title": title, "options": options[1:], "description": desc, "tags": tags,
                       "hashtags": hashtags})
    if not videos:
        problems.append("no videos in the data")
    return data, videos, limits, problems


def card(v, limits):
    e = lambda s: html.escape(str(s), quote=True)
    count = lambda text, lim: f'<span class="n{" over" if len(text) > lim else ""}">{len(text):,}/{lim:,}</span>'
    poster = f' poster="{e(v["cover"])}"' if v.get("cover") else ""
    h = [f'<section id="{e(v["id"])}"><div>',
         f'<video controls preload="none"{poster} src="{e(v["file"])}"></video>']
    if v.get("cover"):
        h.append(f'<a href="{e(v["cover"])}"><img class="cover" src="{e(v["cover"])}" alt="cover of {e(v["id"])}" loading="lazy"></a>')
    h.append(f'<div class="path">{e(v["file"])}</div></div><div>')
    h.append(f'<div class="kind">{e(v.get("platform", ""))}{" · " if v.get("platform") and v.get("label") else ""}{e(v.get("label", ""))}</div>')
    h.append(f'<h2>{e(v["title"])}</h2>')
    h.append(f'<div class="row"><button data-t="{e(v["title"])}">Copy title</button>{count(v["title"], limits["title"])}')
    if v["description"]:
        h.append(f'<button data-t="{e(v["description"])}">Copy description</button>{count(v["description"], limits["description"])}')
    if v["hashtags"]:
        h.append(f'<button data-t="{e(v["hashtags"])}">Copy hashtags</button>')
    if v["tags"]:
        h.append(f'<button data-t="{e(v["tags"])}">Copy tags</button>{count(v["tags"], limits["tags"])}')
    h.append(f'<button data-t="{e(v["title"] + chr(10) + chr(10) + v["description"])}">Copy all</button></div>')
    for o in v["options"]:
        h.append(f'<div class="row"><span class="n">or</span> {e(o)} <button data-t="{e(o)}">Copy</button><span class="n">{len(o)}/{limits["title"]}</span></div>')
    if v["description"]:
        h.append(f'<pre>{e(v["description"])}</pre>')
    if v.get("note"):
        h.append(f'<div class="sub">{e(v["note"])}</div>')
    h.append("</div></section>")
    return "\n".join(h)


def page(data, videos, limits, src="launch.json"):
    e = lambda s: html.escape(str(s), quote=True)
    h = ['<!doctype html>',
         f'<!-- generated by film-launch scripts/make_launch_page.py from {e(src)}; do not edit -->',
         '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         f'<title>{e(data.get("title", "Launch"))}</title><style>{CSS}</style></head><body>',
         f'<header><h1>{e(data.get("title", "Launch"))}</h1><div class="sub">{e(data.get("note", "Nothing here plays by itself."))}</div>']
    if data.get("schedule"):
        h.append("<table><tr><th>When</th><th>What</th><th>Where</th></tr>")
        for s in data["schedule"]:
            h.append(f'<tr><td>{e(s.get("when", ""))}</td><td>{e(s.get("what", ""))}</td><td>{e(s.get("where", ""))}</td></tr>')
        h.append("</table>")
    h.append("</header>")
    current = [v for v in videos if not v.get("superseded")]
    old = [v for v in videos if v.get("superseded")]
    h += [card(v, limits) for v in current]
    if old:
        h.append(f"<details><summary>Superseded versions ({len(old)})</summary>")
        h += [card(v, limits) for v in old]
        h.append("</details>")
    h.append(f"<script>{JS}</script></body></html>")
    return "\n".join(h) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="launch.json, kept in a stage's pages/ folder such as 14-shorts/pages/")
    ap.add_argument("--out", help="the page to write (default: index.html beside the data file)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    path = pathlib.Path(a.data)
    if not path.is_file():
        print(f"make_launch_page: {path} not found", file=sys.stderr)
        return 2
    try:
        data, videos, limits, problems = load(path)
    except json.JSONDecodeError as err:
        print(f"make_launch_page: {path} is not valid JSON: {err}", file=sys.stderr)
        return 2
    for p in problems:
        print("FAIL", p)
    n_old = sum(1 for v in videos if v.get("superseded"))
    print(f"{path}: {len(videos) - n_old} video(s), {n_old} superseded, {len(data.get('schedule', []))} schedule row(s); {len(problems)} problem(s)")
    if problems:
        return 1
    if a.check:
        return 0
    out = pathlib.Path(a.out) if a.out else path.parent / "index.html"
    if out.parent.resolve() != path.parent.resolve():
        print("make_launch_page: --out must be in the data file's folder, because the page's links are relative to it", file=sys.stderr)
        return 2
    tmp = out.with_name(out.name + ".part")
    tmp.write_text(page(data, videos, limits, path.name), encoding="utf-8")
    os.replace(tmp, out)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
