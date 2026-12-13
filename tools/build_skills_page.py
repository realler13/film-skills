#!/usr/bin/env python3
"""Build the Slop Tape skills page (sloptape/skills/index.html) from this repository's skills.

    python3 tools/build_skills_page.py --site <slop tape site checkout> --out <file>

One card per skill, in the order of the README's skill table: its name, what it does in one plain line (its
SHARE-DESCRIPTION.txt), when to use it (a few of the phrases from its description's "Use when ..." sentence), and a
link to its folder on GitHub. A skill published in its own repository (tools/public_tree.py OWN_REPO) links there.

The page takes the site's look from the site itself: the head links, the site menu and the footer are copied from
an existing hand-written page (--template, default sloptape/privacy/index.html), so the site's navigation.py can
refresh them later like any other page. Nothing is deployed; the script only writes --out. Standard library.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from public_tree import OWN_REPO  # noqa: E402

REPO = "https://github.com/realler13/film-skills/tree/main/skills/{name}"
OWN = "https://github.com/realler13/{name}/tree/main/{name}"
CANON = "https://sloptape.com/sloptape/skills/"
TITLE = "Film skills · Slop Tape"
LEDE = ("The open skills we make our films with: one per step, from the first idea to the launch post. They work in "
        "Claude Code, Codex, Gemini CLI and other agents that read Agent Skills. MIT licence.")
E = html.escape


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        if v.startswith('"'):
            try:
                v = json.loads(v)
            except ValueError:
                v = v.strip('"')
        out[k.strip()] = v
    return out


def when(desc, n=4):
    """A few phrases from the description's "Use when/for/it ..." sentence."""
    m = re.search(r"\bUse (?:it )?(?:when|for|whenever)\b(.*)$", desc, re.S)
    if not m:
        return ""
    quoted = re.findall(r"'([^']{3,80})'", m.group(1))
    if quoted:
        return ", ".join(f"“{q}”" for q in quoted[:n])
    s = m.group(1).split(".")[0].strip()
    return s[:160] + ("…" if len(s) > 160 else "")


def order():
    names = re.findall(r"^\| `(film-[a-z-]+)` \|", (ROOT / "README.md").read_text(encoding="utf-8"), re.M)
    rest = sorted(d.name for d in (ROOT / "skills").iterdir() if (d / "SKILL.md").is_file() and d.name not in names)
    return names + rest


def cards():
    out = []
    for name in order():
        d = ROOT / "skills" / name
        if not (d / "SKILL.md").is_file():
            continue
        fm = frontmatter((d / "SKILL.md").read_text(encoding="utf-8"))
        short = (d / "SHARE-DESCRIPTION.txt").read_text(encoding="utf-8").strip() if (d / "SHARE-DESCRIPTION.txt").is_file() else ""
        link = (OWN if name in OWN_REPO else REPO).format(name=name)
        out.append({"name": fm.get("name", name), "what": short, "when": when(fm.get("description", "")), "link": link,
                    "own": name in OWN_REPO})
    return out


def piece(page, start, end):
    i, j = page.find(start), page.find(end)
    if i < 0 or j < 0:
        sys.exit(f"build_skills_page: the template has no {start} ... {end} block")
    return page[i:j + len(end)]


def build(site, template):
    t = (site / template).read_text(encoding="utf-8")
    head_links = "".join(re.findall(r'<link rel="(?:icon|stylesheet)"[^>]*>', t.split("</head>")[0]))
    menu = piece(t, "<!-- site menu -->", "<!-- /site menu -->")
    foot = re.search(r'<footer class="foot">.*?</footer>', t, re.S).group(0)
    cs = cards()
    items = "".join(
        f'<li class="sk-card"><h2><a href="{E(c["link"])}">{E(c["name"])}</a></h2>'
        f'<p class="sk-what">{E(c["what"])}</p>'
        + (f'<p class="sk-when"><b>Use it for</b> {E(c["when"])}</p>' if c["when"] else "")
        + f'<p class="sk-link"><a href="{E(c["link"])}">{"Its own repository" if c["own"] else "Read it on GitHub"} →</a></p></li>'
        for c in cs)
    style = ("<style>.skills{max-width:72rem;margin:0 auto;padding:3rem 1.25rem 4rem;line-height:1.55}"
             ".skills h1{margin-bottom:.25rem}.skills .lede{max-width:44rem;opacity:.85}"
             ".skills .start{margin:1rem 0 2rem}.sk-grid{list-style:none;padding:0;margin:0;display:grid;"
             "grid-template-columns:repeat(auto-fill,minmax(min(20rem,100%),1fr));gap:1rem}"
             ".sk-card{border:1px solid rgba(127,127,127,.35);border-radius:12px;padding:1rem 1.1rem;display:flex;flex-direction:column}"
             ".sk-card h2{font-size:1.1rem;margin:0 0 .4rem;font-family:ui-monospace,monospace}.sk-card h2 a{text-decoration:none}"
             ".sk-what{margin:0 0 .6rem}.sk-when{margin:0 0 .8rem;font-size:.92rem;opacity:.8}"
             ".sk-link{margin:auto 0 0;font-size:.92rem}</style>")
    meta = (f'<link rel="canonical" href="{CANON}"><meta name="description" content="{E(LEDE)}">'
            f'<meta property="og:title" content="{E(TITLE)}"><meta property="og:description" content="{E(LEDE)}">'
            f'<meta property="og:url" content="{CANON}">')
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{E(TITLE)}</title>{meta}{head_links}{style}</head><body>\n{menu}\n"
            '<main id="main"><article class="skills"><h1>Film skills.</h1>'
            f'<p class="lede">{E(LEDE)}</p>'
            '<p class="start">Start with <b>film-director</b>: it holds the steps in order and points to the others. '
            'All of them: <a href="https://github.com/realler13/film-skills">github.com/realler13/film-skills</a>.</p>'
            f'<ul class="sk-grid">{items}</ul></article></main>\n{foot}</body></html>\n'), len(cs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", required=True, type=Path, help="the Slop Tape site checkout (read only)")
    ap.add_argument("--out", required=True, type=Path, help="where to write the page")
    ap.add_argument("--template", default="sloptape/privacy/index.html", help="page to copy the menu and footer from")
    a = ap.parse_args()
    page, n = build(a.site.expanduser(), a.template)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    print(f"wrote {a.out} ({n} skills)")


if __name__ == "__main__":
    main()
