#!/usr/bin/env python3
"""Build a pagekit batch page or validate its data without writing.

  python3 make_launch_page.py launch.json [--out index.html] [--check]

Keep videos and copy relative to the JSON (templates/launch.json.tmpl).
YouTube limits checked 12 Dec 2026. Current videos get paused players, counts and copy buttons. Only long films use posters.
Use film-publish for the film release page. Install film-books alongside this skill
or put its pagekit directory on PYTHONPATH.
"""
import argparse, html, json, os, pathlib, re, sys

sys.dont_write_bytecode = True   # leave no __pycache__ in the skills
from check_youtube_pack import CREDIT, tag_count

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "film-books" / "scripts"))
import pagekit as K

HOME = re.compile(r"/(?:home|Users)/[A-Za-z0-9_.-]+")


def is_short(v):
    name = " ".join(str(v.get(k, "")) for k in ("type", "kind", "platform", "label", "id", "file"))
    return v.get("short") is True or bool(re.search(r"(?<![a-z])shorts?(?![a-z])|9x16|9:16", name, re.I))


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
        if K.failed(v):
            continue
        vid = v.get("id") or "?"
        if vid in seen:
            problems.append(f"{vid}: the id is used twice")
        seen.add(vid)
        raw_title = text_of(v, "title", root, problems)
        options = [m.group(1).strip() for m in re.finditer(r"^\d+\. (.+)$", raw_title, re.M)]
        title = options[0] if options else raw_title.strip()
        desc = text_of(v, "description", root, problems)
        tags = text_of(v, "tags", root, problems).strip()
        if is_short(v) and any(v.get(k) for k in ("cover", "poster", "thumbnail")):
            problems.append(f"{vid}: a Short uses frame 0, remove the separate cover")
        platform = str(v.get("platform", "YouTube")).strip().casefold()
        if "youtube" in platform or platform in ("short", "shorts", "yt"):
            if not data.get("older_film") and CREDIT not in desc.splitlines():   # older films keep their posted wording
                problems.append(f"{vid}: missing standalone film skills credit")
            if re.search(r"[<>]", raw_title + desc):
                problems.append(f"{vid}: angle brackets in YouTube copy")
        for key in ("file", "cover"):
            if v.get(key) and not (root / v[key]).is_file():
                problems.append(f"{vid}: {key} not found: {v[key]}")
        if not v.get("file"):
            problems.append(f"{vid}: no file")
        if not title:
            problems.append(f"{vid}: no title")
        texts = [("title", t) for t in (options or [title])] + [("description", desc), ("tags", tags)]
        for name, text in texts:
            size = tag_count(text) if name == "tags" else len(text)
            if size > limits[name] or (name == "title" and size >= limits[name]):
                problems.append(f"{vid}: {name} is {size:,} characters (limit {limits[name]:,})")
            if HOME.search(text):
                problems.append(f"{vid}: {name} holds a home-folder path")
            for word in forbid:
                if word in text.lower():
                    problems.append(f"{vid}: {name} still contains {word!r}")
        if any(HOME.search(str(v.get(k, ""))) for k in ("file", "cover", "label", "note")):
            problems.append(f"{vid}: use project-relative paths")
        lines = desc.splitlines()
        hashtags = lines[-1] if lines and all(w.startswith("#") for w in lines[-1].split()) and lines[-1].strip() else ""
        videos.append({**v, "id": vid, "title": title, "options": options[1:], "description": desc, "tags": tags,
                       "hashtags": hashtags})
    if not videos:
        problems.append("no videos in the data")
    return data, videos, limits, problems


def card(v, limits):
    e = html.escape
    label = " · ".join(filter(None, (v.get("platform"), v.get("label") or v["id"])))
    poster = f' poster="{e(v["cover"])}"' if v.get("cover") else ""
    h = [f'<article class="card" id="{e(v["id"])}"><header>{e(label)}</header>',
         f'<h3>{e(v["title"])}</h3><div class="tries"><figure>',
         f'<video controls playsinline preload="metadata"{poster} src="{e(v["file"])}"></video>',
         f'<figcaption>{e(v["file"])}</figcaption></figure>']
    if v.get("cover"):
        h.append(K.picture(v["cover"], alt=f'Cover of {v["id"]}'))
    h.append("</div>")
    for key in ("title", "description", "hashtags", "tags"):
        value = v[key]
        if value:
            n = tag_count(value) if key == "tags" else len(value)
            count = f" {n:,}/{limits[key]:,}" if key in limits else ""
            h.append(K.copy_button(value, "Copy " + key) + count + " ")
    h.append(K.copy_button(v["title"] + "\n\n" + v["description"], "Copy all"))
    for t in v["options"]:
        h.append(f'<p>{e(t)} {K.copy_button(t)} {len(t)}/{limits["title"]}</p>')
    if v["description"]:
        h.append(f'<pre>{e(v["description"])}</pre>')
    if v.get("note"):
        h.append(f'<p class="note">{e(v["note"])}</p>')
    return "".join(h) + "</article>"


def page(data, videos, limits, src="launch.json"):
    title = data.get("title", "Launch")
    h = [K.header("Launch", title, html.escape(data.get("note", "Ready for review.")))]
    rows = [[s.get(k, "") for k in ("when", "what", "where")] for s in data.get("schedule", []) if not K.failed(s)]
    if rows:
        h.append(K.table(["When", "What", "Where"], rows))
    h.extend(card(v, limits) for v in videos)
    return K.page(title, "".join(h), store=f"{title}:launch", generated_by=f"make_launch_page.py from {src}")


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
    n_old = len(data.get("videos", [])) - len(videos)
    print(f"{path}: {len(videos)} video(s), {n_old} omitted, {len(data.get('schedule', []))} schedule row(s); {len(problems)} problem(s)")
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
