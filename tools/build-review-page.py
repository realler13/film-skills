#!/usr/bin/env python3
"""Render release/index.html: the release review page, one tab per document in DOCS.

    python3 tools/build-review-page.py           # write release/index.html
    python3 tools/build-review-page.py --check   # build in memory, check every link, write nothing

Tabs (the DOCS list below): the publish checklist, the LinkedIn post, the GitHub about text and the release notes
(all in release/), README.md, CHANGELOG.md, PUBLISHING.md, two research notes (research/LESSONS-FILMS-3-4.md,
research/REVIEW-RELEASE.md) and the licence. The page is private: it reads research/ and is never part of a public
tree. Standard library only: the Markdown is converted by the small converter below, which covers what these
documents use (headings, paragraphs, tables, nested lists, fenced code, bold, italic, code spans, links). No
network fonts or scripts. WIKI_TAB, PROJECT_PAGES and wiki_tab() are left from the film project this tool was
copied from and are not used by build().

Every local link is checked against the disk and every in-page link against the ids on the page; the build fails
on one that does not resolve. Web links are counted, not fetched.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "release"
OUT = OUT_DIR / "index.html"

# tab id, tab label, source Markdown (relative to the project root)
DOCS = [
    ("checklist", "Publish checklist", "release/CHECKLIST.md"),
    ("post", "LinkedIn post", "release/LINKEDIN-POST.txt"),
    ("about", "GitHub about", "release/GITHUB-ABOUT.txt"),
    ("notes", "Release notes", "release/RELEASE-NOTES-v1.0.md"),
    ("readme", "README", "README.md"),
    ("changelog", "Changelog", "CHANGELOG.md"),
    ("publishing", "Quotes to strike", "PUBLISHING.md"),
    ("lessons", "Lessons, films 3-4", "research/LESSONS-FILMS-3-4.md"),
    ("review", "Release review", "research/REVIEW-RELEASE.md"),
    ("licence", "Licence", "LICENSE"),
]
WIKI_TAB = ("wiki", "Sources wiki")

# other pages of this project worth a link from the wiki tab: (path from the root, what it is)
PROJECT_PAGES = [
    ("06-production/index-production.html", "Production hub: summary, props, stills, scenes, motion ideas, screens"),
    ("06-production/flow.html", "Flow page: the clips to generate now"),
    ("06-production/flow-all.html", "Flow page: every clip"),
    ("06-production/screens.html", "Screens board: every moment a screen shows something"),
    ("06-production/board/index.html", "Board: one card per clip, every still on disk"),
    ("04-archive/comments/index.html", "Comment board"),
    ("04-archive/inserts/guest-channels.html", "Guest channel guide"),
    ("index.html", "Project player"),
]

problems = []
web_links = 0


def slug(text):
    """A heading's id, the way GitHub makes it."""
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


class Doc:
    """One Markdown file turned into the HTML of one tab."""

    def __init__(self, tab, path, tab_of):
        self.tab = tab
        self.path = ROOT / path
        self.rel = path
        self.tab_of = tab_of      # resolved source path -> tab id
        self.ids = set()
        self.anchors = []         # in-page targets to check once every tab is built
        self.title = ""

    # ---- inline ----------------------------------------------------------------------------------------------

    def href(self, url):
        global web_links
        if re.match(r"^(https?:|mailto:)", url):
            web_links += 1
            return url
        if url.startswith("#"):
            target = f"{self.tab}--{url[1:]}"
            self.anchors.append((target, url))
            return "#" + target
        target, _, frag = url.partition("#")
        dest = (self.path.parent / target.replace("%20", " ")).resolve()
        if dest in self.tab_of:
            tab = self.tab_of[dest]
            if frag:
                self.anchors.append((f"{tab}--{frag}", url))
                return f"#{tab}--{frag}"
            return f"#{tab}"
        if not dest.exists():
            problems.append(f"{self.rel}: link to a missing file: {url}")
        out = os.path.relpath(dest, OUT_DIR).replace(" ", "%20")
        return out + ("#" + frag if frag else "")

    def inline(self, text):
        keep = []

        def stash(value):
            keep.append(value)
            return f"\x00{len(keep) - 1}\x00"

        text = re.sub(r"`([^`]+)`", lambda m: stash("<code>" + html.escape(m.group(1)) + "</code>"), text)
        text = text.replace("\\|", "|")
        text = html.escape(text, quote=False)

        def link(m):
            label, url = m.group(1), html.unescape(m.group(2))
            return stash(f'<a href="{html.escape(self.href(url))}">') + label + stash("</a>")

        def image(m):
            alt, url = m.group(1), html.unescape(m.group(2))
            return stash(f'<figure class="fig"><a href="{html.escape(self.href(url))}"><img src="{html.escape(self.href(url))}" alt="{alt.replace(chr(34), "&quot;")}" loading="lazy"></a>'
                         + (f'<figcaption>{alt}</figcaption>' if alt else '') + '</figure>')

        text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", image, text)
        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)

        def bare(m):
            global web_links
            url = m.group(0).rstrip(".,;:")
            rest = m.group(0)[len(url):]
            web_links += 1
            return stash(f'<a href="{url}">{url}</a>') + rest

        text = re.sub(r"https?://[^\s<)]+", bare, text)
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
        for _ in range(3):
            text = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)
        return text

    # ---- blocks ----------------------------------------------------------------------------------------------

    def heading(self, level, text):
        body = self.inline(text)
        base = slug(body)
        name, n = base, 1
        while f"{self.tab}--{name}" in self.ids:
            name = f"{base}-{n}"
            n += 1
        self.ids.add(f"{self.tab}--{name}")
        if level == 1 and not self.title:
            self.title = re.sub(r"<[^>]+>", "", body)
        return f'<h{level} id="{self.tab}--{name}">{body}</h{level}>'

    def table(self, rows):
        def cells(line):
            line = line.strip()
            line = line[1:] if line.startswith("|") else line
            line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
            return [c.strip() for c in re.split(r"(?<!\\)\|", line)]

        head = cells(rows[0])
        align = []
        for c in cells(rows[1]):
            align.append(' class="r"' if c.endswith(":") and not c.startswith(":") else "")
        out = [f'<div class="tw"><table class="c{min(len(head), 6)}"><thead><tr>']
        out += [f"<th{align[i] if i < len(align) else ''}>{self.inline(c)}</th>" for i, c in enumerate(head)]
        out.append("</tr></thead><tbody>")
        for line in rows[2:]:
            out.append("<tr>")
            for i, c in enumerate(cells(line)):
                out.append(f"<td{align[i] if i < len(align) else ''}>{self.inline(c)}</td>")
            out.append("</tr>")
        out.append("</tbody></table></div>")
        return "".join(out)

    ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")

    def list_block(self, lines):
        """Lines of one list (items, their continuation lines and nested lists) -> HTML."""
        first = self.ITEM.match(lines[0])
        indent = len(first.group(1))
        tag = "ol" if first.group(2)[0].isdigit() else "ul"
        items, current = [], None
        for line in lines:
            m = self.ITEM.match(line)
            if m and len(m.group(1)) == indent:
                current = {"text": [m.group(3)], "sub": []}
                items.append(current)
            elif m and len(m.group(1)) > indent or current["sub"]:
                current["sub"].append(line)
            else:
                current["text"].append(line.strip())
        out = [f"<{tag}>"]
        for item in items:
            sub = [s for s in item["sub"] if s.strip()]
            out.append("<li>" + self.inline(" ".join(item["text"])) + (self.list_block(sub) if sub else "") + "</li>")
        out.append(f"</{tag}>")
        return "".join(out)

    def render(self):
        lines = self.path.read_text(encoding="utf-8").split("\n")
        out, i, n = [], 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
            elif line.startswith("```"):
                j = i + 1
                while j < n and not lines[j].startswith("```"):
                    j += 1
                out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>")
                i = j + 1
            elif re.match(r"^#{1,6} ", line):
                marks, text = line.split(" ", 1)
                out.append(self.heading(len(marks), text.strip()))
                i += 1
            elif re.match(r"^(-{3,}|\*{3,})\s*$", line):
                out.append("<hr>")
                i += 1
            elif line.lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", lines[i + 1]):
                j = i
                while j < n and lines[j].lstrip().startswith("|"):
                    j += 1
                out.append(self.table(lines[i:j]))
                i = j
            elif self.ITEM.match(line):
                j = i
                while j < n and (self.ITEM.match(lines[j]) or (lines[j].strip() and lines[j].startswith(" "))
                                 or (not lines[j].strip() and j + 1 < n
                                     and (self.ITEM.match(lines[j + 1]) or lines[j + 1].startswith("  ")))):
                    j += 1
                out.append(self.list_block([x for x in lines[i:j] if x.strip()]))
                i = j
            elif line.startswith(">"):
                j = i
                while j < n and lines[j].startswith(">"):
                    j += 1
                out.append("<blockquote><p>" + self.inline(" ".join(x[1:].strip() for x in lines[i:j]))
                           + "</p></blockquote>")
                i = j
            else:
                j = i
                while j < n and lines[j].strip() and not re.match(r"^(#{1,6} |```|>|\s*\|)", lines[j]) \
                        and not self.ITEM.match(lines[j]):
                    j += 1
                j = max(j, i + 1)
                out.append("<p>" + self.inline(" ".join(x.strip() for x in lines[i:j])) + "</p>")
                i = j
        return "\n".join(out)


def wiki_tab():
    """Links to the sources wiki and the project's other pages, each checked on disk."""
    film = json.loads((ROOT / "wiki/film.json").read_text(encoding="utf-8"))
    rows = []
    for page in film["pages"]:
        path = ROOT / "wiki" / page["html"]
        if not path.exists():
            problems.append(f"wiki tab: missing {path.relative_to(ROOT)}")
        rows.append((os.path.relpath(path, OUT_DIR), page["title"], "wiki/" + page["html"]))
    out = [f'<h1 id="wiki--top">The sources wiki</h1>',
           f'<p>The wiki is one film\'s section of the later series site. It was built {html.escape(film["built"])} by '
           "<code>tools/build-wiki.py</code> and is not published anywhere. Its machine-readable summary is "
           f'<a href="{os.path.relpath(ROOT / "wiki/film.json", OUT_DIR)}">wiki/film.json</a>.</p>',
           '<div class="tw"><table class="c2"><thead><tr><th>Page</th><th>File</th></tr></thead><tbody>']
    for href, title, shown in rows:
        out.append(f'<tr><td><a href="{html.escape(href)}">{html.escape(title)}</a></td>'
                   f"<td><code>{html.escape(shown)}</code></td></tr>")
    out.append("</tbody></table></div>")
    out.append('<h2 id="wiki--project-pages">Other pages of this project</h2>')
    out.append('<div class="tw"><table class="c2"><thead><tr><th>Page</th><th>What it is</th></tr></thead><tbody>')
    for rel, what in PROJECT_PAGES:
        if not (ROOT / rel).exists():
            problems.append(f"wiki tab: missing {rel}")
            continue
        href = os.path.relpath(ROOT / rel, OUT_DIR)
        out.append(f'<tr><td><a href="{html.escape(href)}"><code>{html.escape(rel)}</code></a></td>'
                   f"<td>{html.escape(what)}</td></tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


CSS = """
:root{--bg:#f7f4ee;--paper:#fffdf9;--ink:#1c1e24;--soft:#4a4f58;--dim:#6b707a;--line:#e3ddd2;--rule:#d6cfc2;
--acc:#a4472e;--acc2:#0e6b67;--tint:#f2ece2;--th:#efe8dc;
--sans:"Noto Sans","Liberation Sans",system-ui,sans-serif;--serif:"Noto Serif","Liberation Serif",Georgia,serif;
--mono:"JetBrainsMono NF","Liberation Mono",ui-monospace,monospace;color-scheme:light}
*{box-sizing:border-box}
html{scroll-padding-top:150px;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:400 19px/1.7 var(--serif);text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased}
header{position:sticky;top:0;z-index:3;background:rgba(255,253,249,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);box-shadow:0 1px 12px rgba(40,30,10,.06)}
header>*{max-width:1180px;margin-left:auto;margin-right:auto;padding-left:28px;padding-right:28px}
header .t{font:700 15px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin:0 auto;padding-top:18px}
.sub{font:400 15px/1.5 var(--sans);color:var(--dim);margin-top:6px}
nav{display:flex;flex-wrap:wrap;gap:8px;padding-top:14px;padding-bottom:14px}
nav a{flex:none;padding:9px 16px;border:1px solid var(--line);border-radius:999px;background:var(--paper);color:var(--soft);text-decoration:none;font:600 15px/1.2 var(--sans);white-space:nowrap;transition:background .15s,color .15s,border-color .15s}
nav a:hover{border-color:var(--rule);color:var(--ink)}
nav a.on{background:var(--ink);border-color:var(--ink);color:#fff}
main{max-width:1180px;margin:0 auto;padding:8px 28px 120px}
section.tab{background:var(--paper);border:1px solid var(--line);border-radius:14px;margin-top:28px;padding:40px clamp(20px,5vw,64px) 56px;box-shadow:0 2px 24px rgba(40,30,10,.05)}
.js section.tab{display:none}.js section.tab.on{display:block}
.src{font:400 14px/1.5 var(--sans);color:var(--dim);margin:0 0 18px}
h1,h2,h3,h4{font-family:var(--sans);color:var(--ink);letter-spacing:-.01em}
h1{font-size:clamp(30px,4vw,40px);line-height:1.15;font-weight:800;margin:8px 0 22px;max-width:30ch}
h2{font-size:clamp(23px,2.6vw,28px);line-height:1.25;font-weight:700;margin:56px 0 14px;padding-top:22px;border-top:1px solid var(--line)}
h2:first-of-type{border-top:0;padding-top:0;margin-top:34px}
h3{font-size:21px;line-height:1.3;font-weight:700;margin:36px 0 10px;color:var(--acc)}
h4{font-size:18px;font-weight:700;margin:28px 0 8px}
p,ul,ol,blockquote,pre{max-width:72ch}
p{margin:0 0 18px}
ul,ol{padding-left:1.3em;margin:0 0 20px}li{margin:8px 0;padding-left:.15em}li>ul,li>ol{margin:6px 0 6px}
li::marker{color:var(--acc)}
strong,b{font-weight:700;color:#111}
em{font-style:italic}
a{color:var(--acc2);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;overflow-wrap:anywhere}
a:hover{color:var(--acc)}
code{font:500 .82em/1.4 var(--mono);background:var(--tint);border:1px solid var(--line);border-radius:5px;padding:.08em .35em;overflow-wrap:anywhere}
pre{background:var(--tint);border:1px solid var(--line);border-radius:10px;padding:16px 18px;overflow-x:auto;font:500 15px/1.55 var(--mono)}
pre code{background:none;border:0;padding:0;font-size:inherit}
blockquote{margin:0 0 20px;padding:4px 0 4px 22px;border-left:4px solid var(--acc);color:var(--soft);font-style:italic}
hr{border:0;border-top:1px solid var(--line);margin:40px 0}
.tw{overflow-x:auto;margin:22px 0 30px;border:1px solid var(--line);border-radius:12px;background:var(--paper)}
table{border-collapse:separate;border-spacing:0;width:100%;font:400 16px/1.55 var(--sans)}
th,td{border-bottom:1px solid var(--line);padding:12px 16px;vertical-align:top;text-align:left}
tbody tr:nth-child(even) td{background:#fbf8f2}
tbody tr:hover td{background:var(--tint)}
tr:last-child td{border-bottom:0}
th{position:sticky;top:0;background:var(--th);font:700 14px/1.3 var(--sans);letter-spacing:.03em;text-transform:uppercase;color:var(--soft);white-space:nowrap}
td code{font-size:.85em}
td.r,th.r{text-align:right;white-space:nowrap}
table.c5{min-width:1250px}table.c6{min-width:1300px}table.c4{min-width:760px}table.c3{min-width:560px}
table.c5 td:first-child,table.c5 th:first-child{position:sticky;left:0;background:var(--th);font-weight:700;min-width:140px;max-width:170px;z-index:1}
@media (max-width:760px){body{font-size:18px}header>*{padding-left:16px;padding-right:16px}main{padding:4px 12px 80px}
section.tab{padding:26px 18px 40px;border-radius:10px;margin-top:18px}nav a{padding:8px 13px;font-size:14px}
table{font-size:15px}th,td{padding:10px 12px}table.c5 td:first-child,table.c5 th:first-child{min-width:104px;max-width:120px;font-size:14px}}
figure.fig{margin:24px 0 30px;max-width:none}figure.fig img{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);box-shadow:0 6px 30px rgba(40,30,10,.12)}figure.fig figcaption{font:400 15px/1.5 var(--sans);color:var(--dim);margin-top:10px}
@media print{header{position:static;box-shadow:none}section.tab{display:block!important;box-shadow:none;border:0;page-break-after:always}}
"""

JS = """
(function(){
  var tabs=[].slice.call(document.querySelectorAll('nav a')),secs=[].slice.call(document.querySelectorAll('section.tab'));
  document.documentElement.classList.add('js');
  function show(id,keep){
    var found=false;
    secs.forEach(function(s){var on=s.id===id;s.classList.toggle('on',on);found=found||on});
    if(!found){return false}
    tabs.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+id)});
    try{localStorage.setItem('skills-review-tab',id)}catch(e){}
    if(!keep){window.scrollTo(0,0)}
    return true;
  }
  function route(first){
    var h=decodeURIComponent(location.hash.slice(1));
    if(h){
      var el=document.getElementById(h);
      if(el){
        var sec=el.closest('section.tab');
        if(sec){show(sec.id,el!==sec);if(el!==sec){el.scrollIntoView()}return}
      }
    }
    var last=null;try{last=localStorage.getItem('skills-review-tab')}catch(e){}
    if(!(first&&last&&show(last))){show(secs[0].id)}
  }
  window.addEventListener('hashchange',function(){route(false)});
  route(true);
})();
"""


def build():
    tab_of = {(ROOT / path).resolve(): tab for tab, _, path in DOCS}
    docs = [(tab, label, Doc(tab, path, tab_of)) for tab, label, path in DOCS]
    panels, ids = [], set()
    for tab, label, doc in docs:
        body = doc.render()
        ids |= doc.ids | {tab}
        src = os.path.relpath(doc.path, OUT_DIR)
        panels.append(f'<section class="tab" id="{tab}">\n<p class="src">Rendered from '
                      f'<a href="{html.escape(src)}"><code>{html.escape(doc.rel)}</code></a></p>\n{body}\n</section>')
    ids |= {WIKI_TAB[0], "wiki--top", "wiki--project-pages"}
    for _, _, doc in docs:
        for target, url in doc.anchors:
            if target not in ids:
                problems.append(f"{doc.rel}: in-page link with no target: {url}")
    nav = "".join(f'<a href="#{tab}">{html.escape(label)}</a>'
                  for tab, label in [(t, l) for t, l, _ in docs])
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f"<title>film-skills release</title><style>{CSS}</style></head><body>\n"
            '<header><p class="t">film-skills · release review</p>'
            '<div class="sub">Everything for publishing the film skills: the checklist, the LinkedIn post, the README, the lessons and the review. Built by <code>tools/build-review-page.py</code>; edit the Markdown, not this page.</div>'
            f"<nav>{nav}</nav></header>\n<main>\n" + "\n".join(panels) + "\n</main>\n"
            f"<script>{JS}</script></body></html>\n")
    return page


def check_page(page):
    """Every href in the finished page: a file on disk, an id on the page, or a web address."""
    ids = set(re.findall(r'\sid="([^"]+)"', page))
    local = 0
    for href in re.findall(r'href="([^"]+)"', page):
        href = html.unescape(href)
        if re.match(r"^(https?:|mailto:)", href):
            continue
        if href.startswith("#"):
            if href[1:] not in ids:
                problems.append(f"page: no id for {href}")
            continue
        local += 1
        target = (OUT_DIR / href.split("#")[0].replace("%20", " ")).resolve()
        if not target.exists():
            problems.append(f"page: missing file for {href}")
    if re.search(r'(src|href)="https?://[^"]+\.(js|css|woff2?)', page) or "<link" in page:
        problems.append("page: loads something from the network")
    return local, len(ids)


def main():
    page = build()
    local, ids = check_page(page)
    if problems:
        for p in sorted(set(problems)):
            print("BROKEN", p)
        sys.exit(1)
    print(f"links: {local} local files and {ids} in-page targets resolve; {web_links} web links not fetched")
    if "--check" in sys.argv:
        print("check only: nothing written")
        return
    tmp = OUT.with_suffix(".html.tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, OUT)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
