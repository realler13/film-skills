#!/usr/bin/env python3
"""Build the shot list page from SHOT-LIST.md: the same plan as one offline page with a paused player.

    python3 build_shot_list_page.py 06-production/SHOT-LIST.md --master 01-song/media/master.wav
    python3 build_shot_list_page.py 06-production/SHOT-LIST.md --master 01-song/media/master.wav --fps 30 \\
        --out 06-production/pages/shot-list.html --check

Run from the film root (the numbered folder standard of film-project, references/layout.md). The page goes to
the pages/ folder beside the Markdown: 06-production/pages/shot-list.html.

The Markdown is the source (film-ideation writes it, film-project's check_shot_list.py checks it); the page is
generated and never edited. Every table becomes an HTML table. The shot table (the one whose header starts
"| ID | IN | OUT") gets a button per row that moves the playhead to the shot's first frame without playing, an
anchor per shot id (shot-list.html#S040), and a highlight that follows the playhead. Film 7 built
its page this way; the production page and the bibles link to the anchors.

Links in the Markdown are kept when the target exists and fail the build when it does not. The player is
<audio preload="metadata"> (or <video> for --master *.mp4); nothing autoplays. Written to a .part file and
renamed. Standard library only. Exit 0 written, 1 a check failed, 2 bad input.
"""
import argparse
import html
import os
import re
import sys
from pathlib import Path

E = html.escape


class Doc:
    def __init__(self, src, out):
        self.src = Path(src).resolve()
        self.outdir = Path(out).resolve().parent
        self.missing = []

    def inline(self, text):
        out, pos = [], 0
        for m in re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
            out.append(self.fmt(text[pos:m.start()]))
            label, url = m.groups()
            if re.match(r"^(https?:|mailto:|#)", url):
                out.append(f"<a href='{E(url, quote=True)}'>{self.fmt(label)}</a>")
            else:
                path, _, frag = url.partition("#")
                target = (self.src.parent / path).resolve()
                if target.exists():
                    rel = os.path.relpath(target, self.outdir) + (f"#{frag}" if frag else "")
                    out.append(f"<a href='{E(rel, quote=True)}'>{self.fmt(label)}</a>")
                else:
                    self.missing.append(url)
                    out.append(self.fmt(label))
            pos = m.end()
        out.append(self.fmt(text[pos:]))
        return "".join(out)

    @staticmethod
    def fmt(text):
        t = E(text)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        return t


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


STYLE = """
:root{color-scheme:light dark;--bg:#f7f4ee;--panel:#fff;--ink:#1c1a26;--dim:#5d5970;--line:#d9d4e3;--acc:#6d4fd8;--hi:#fff2a8;--head:#ece7f6}
@media (prefers-color-scheme:dark){:root{--bg:#171622;--panel:#211f30;--ink:#fcf7ee;--dim:#b9b2c9;--line:#45425a;--acc:#d4cbff;--hi:#4a4420;--head:#2b2940}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:1500px;margin:auto;padding:0 16px 80px}h1{font-size:clamp(2rem,6vw,3.6rem);line-height:1;margin:.6em 0 .3em}
h2{margin:2rem 0 .6rem;padding-top:1rem;border-top:1px solid var(--line)}p,li{max-width:80ch}a{color:var(--acc)}code{font-size:.88em}
.player{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 0;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.player audio,.player video{flex:1 1 320px;min-width:0;width:100%;max-height:40vh}#now{font:600 .9rem ui-monospace,monospace;min-width:18ch}
.scroll{overflow:auto;max-width:100%;border:1px solid var(--line);background:var(--panel)}.shots{max-height:78vh}
table{border-collapse:collapse;width:100%;font-size:.86rem}th,td{text-align:left;vertical-align:top;padding:.4rem .5rem;border-bottom:1px solid var(--line)}
thead th{position:sticky;top:0;background:var(--head);z-index:2;white-space:nowrap}.shots table{min-width:1300px}
button{font:600 .82rem ui-monospace,monospace;padding:.2rem .45rem;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:4px;cursor:pointer}
tr.playing td{background:var(--hi)}footer{margin-top:3rem;color:var(--dim);font-size:.9rem}
"""

SCRIPT = """
(function(){var a=document.getElementById('master'),now=document.getElementById('now'),FPS=+a.dataset.fps,cur=null;
var rows=[].slice.call(document.querySelectorAll('tr[data-in]'));
function tc(f){var s=Math.floor(f/FPS),ff=f-s*FPS,m=Math.floor(s/60);s%=60;return String(m).padStart(2,'0')+':'+String(s).padStart(2,'0')+':'+String(ff).padStart(2,'0')}
function mark(scroll){var f=Math.floor(a.currentTime*FPS+1e-6),r=rows.find(function(x){return f>=+x.dataset.in&&f<+x.dataset.out});
 now.textContent=tc(f)+' · '+(r?r.id:'');if(r!==cur){if(cur)cur.classList.remove('playing');if(r){r.classList.add('playing');
 if(scroll){var box=r.closest('.shots');if(box)box.scrollTop=r.offsetTop-40}}cur=r}}
a.addEventListener('timeupdate',function(){mark(!a.paused)});a.addEventListener('seeked',function(){mark(true)});
// a jump moves the playhead to the middle of the shot's first frame and never starts playback
document.querySelectorAll('button.jump').forEach(function(b){b.addEventListener('click',function(){a.pause();a.currentTime=(+b.dataset.f+0.5)/FPS;mark(true)})});
})();
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shotlist", help="06-production/SHOT-LIST.md")
    ap.add_argument("--master", required=True, help="the master WAV in 01-song/media/ (or a reference film) the buttons seek in")
    ap.add_argument("--fps", type=float, default=30, help="the project frame rate (default 30)")
    ap.add_argument("--title", help="page title (default: the Markdown's first heading)")
    ap.add_argument("--out", help="default: pages/shot-list.html beside the Markdown (06-production/pages/shot-list.html)")
    ap.add_argument("--check", action="store_true", help="validate and report; write nothing")
    a = ap.parse_args()
    src = Path(a.shotlist)
    if not src.is_file():
        print(f"build_shot_list_page: {src} not found", file=sys.stderr)
        sys.exit(2)
    out = Path(a.out) if a.out else src.parent / "pages" / (src.stem.lower() + ".html")
    d = Doc(src, out)
    master = Path(a.master)
    fails = []
    if not master.exists():
        fails.append(f"the master {a.master} is not on disk")
    mrel = E(os.path.relpath(master.resolve(), out.resolve().parent), quote=True)

    lines = src.read_text(encoding="utf-8").splitlines()
    body, title, shots, ids = [], a.title, 0, set()
    i = 0
    in_list = False
    while i < len(lines):
        line = lines[i]
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|\s*:?-", lines[i + 1]):
            head = cells(line)
            is_shots = [h.upper() for h in head[:3]] == ["ID", "IN", "OUT"]
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                c = cells(lines[i])
                if is_shots and re.match(r"^[A-Z]+\d+[a-z]?$", c[0]) and c[1].isdigit() and c[2].isdigit():
                    if c[0] in ids:
                        fails.append(f"shot id {c[0]} appears twice")
                    ids.add(c[0])
                    shots += 1
                    rows.append(f"<tr id='{E(c[0])}' data-in='{c[1]}' data-out='{c[2]}'><td><button class='jump' data-f='{c[1]}' "
                                f"aria-label='Move the playhead to {E(c[0])}'>{E(c[0])}</button></td>"
                                + "".join(f"<td>{d.inline(x)}</td>" for x in c[1:]) + "</tr>")
                else:
                    rows.append("<tr>" + "".join(f"<td>{d.inline(x)}</td>" for x in c) + "</tr>")
                i += 1
            cls = "scroll shots" if is_shots else "scroll"
            body.append(f"<div class='{cls}'><table><thead><tr>" + "".join(f"<th>{d.inline(h)}</th>" for h in head)
                        + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
            continue
        if in_list and not re.match(r"^\s*[-*] ", line):
            body.append("</ul>")
            in_list = False
        if line.startswith("<!--"):
            pass
        elif m := re.match(r"^(#{1,4}) (.*)", line):
            n = len(m.group(1))
            if n == 1 and not title:
                title = m.group(2)
            body.append(f"<h{n}>{d.inline(m.group(2))}</h{n}>")
        elif m := re.match(r"^\s*[-*] (.*)", line):
            if not in_list:
                body.append("<ul>")
                in_list = True
            body.append(f"<li>{d.inline(m.group(1))}</li>")
        elif line.strip():
            body.append(f"<p>{d.inline(line)}</p>")
        i += 1
    if in_list:
        body.append("</ul>")
    if not shots:
        fails.append("no shot table found (a table whose header starts | ID | IN | OUT |)")
    for m in d.missing:
        fails.append(f"a link in the Markdown points to a file that is not on disk: {m}")

    tag = "video" if master.suffix.lower() in (".mp4", ".mov", ".webm") else "audio"
    player = (f"<div class='player'><{tag} id='master' controls preload='metadata' data-fps='{a.fps:g}' src='{mrel}'></{tag}>"
              f"<span id='now'></span></div>")
    page = (f"<!doctype html>\n<!-- generated by film-books scripts/build_shot_list_page.py from SHOT-LIST.md; do not edit -->\n<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{E(title or 'Shot list')}</title><style>{STYLE}</style></head><body><main>{player}" + "\n".join(body)
            + f"<footer>Built from <code>{E(src.name)}</code> by film-books build_shot_list_page.py. Never edit this page: "
              "change the Markdown and build again. Nothing plays until you press play.</footer></main>"
            + f"<script>{SCRIPT}</script></body></html>")
    print(f"{out}: {shots} shot rows")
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
