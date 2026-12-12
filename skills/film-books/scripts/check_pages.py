#!/usr/bin/env python3
"""The page check (film 7's review stop 4): every link, anchor and image of the project's pages, no autoplay,
and the page weight; optionally renders each page at 1440 and 390 px wide, light and dark, in headless Chromium.

    python3 check_pages.py 06-production/pages/PRODUCTION.html 06-production/pages/shot-list.html \
        06-production/pages/spaces.html --render 06-production/out/page-shots
    python3 check_pages.py 12-notes/pages/review-v4b.html --render 12-notes/out/page-shots-v4b
    python3 check_pages.py */pages/*.html --max-mb 5

Fails (exit 1) on:
  - a local link (href, src, poster) whose file is not on disk;
  - an anchor (#id, or other.html#id) that names no element id in its page;
  - an autoplay attribute on any element;
  - an image or script loaded from the network (pages are offline: a link to a web page is fine);
  - a base64 data: image (images are files; one film's board carried 105 MB of them);
  - a decision away from its picture (director, 11 Dec 2026: "when you want a decision, that decision needs to come
    next to picture, I can't go up and down and up and down to get the number which you've decided to give to a
    picture"): a question in a page's Decide list (id="decisions") that names a picture by number or letter
    ("take 2", "picture B"). The check is a guard, not a proof; the look decides.
Warns on preload="auto" and on a page heavier than --max-mb (the HTML plus every local image it shows,
loaded lazily or not; videos are listed but not counted, since they load on demand).

--render DIR writes DIR/<page>-1440-light.png, -1440-dark.png, -390-light.png and -390-dark.png with chromium (or
chromium-browser, google-chrome; prefers-color-scheme set through --blink-settings, 8 s of virtual time so a scripted page draws before the shot) for a person or an agent to look
at: the check proves the links, only looking proves the page, and a page is done only when all four have been
looked at. An interactive page (film-blockout's locations page) needs its own acceptance run as well. Screenshots are media: in the film folder standard they go in the stage's out/ folder (git-ignored),
such as 06-production/out/page-shots. Use a folder on disk, not a RAM-backed /tmp. Standard library only. Exit 0 passed, 1 failed, 2 bad input.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


PIC_BY_NUMBER = re.compile(   # the same pattern as pagekit._PIC_BY_NUMBER
    r"\b(?i:pictures?|images?|pics?|stills?|frames?|tries|try|takes?|clips?|sheets?|versions?|options?|variants?|"
    r"thumbnails?|candidates?)\s*(#|(?i:no)\.?\s*)?(\d+|[A-H])\b(?!\s*(s|sec|seconds|px|%))")


def far_decisions(text):
    """Questions and options in the Decide list (id="decisions") that name a picture by number or letter."""
    m = re.search(r'<div[^>]*id="decisions"[^>]*>(.*?)<textarea id="jsonout"|<div[^>]*id="decisions"[^>]*>(.*)', text, re.S)
    if not m:
        return []
    block = m.group(1) or m.group(2) or ""
    found = []
    for q in re.findall(r'data-question="([^"]*)"', block) + re.findall(r'<label[^>]*>(.*?)</label>', block, re.S):
        plain = re.sub(r"<[^>]+>", "", q)
        hit = PIC_BY_NUMBER.search(plain)
        if hit:
            found.append(f"{plain.strip()[:60]!r} ({hit.group(0)})")
    return found


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.refs, self.autoplay, self.preload_auto = set(), [], [], 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        for k in ("id", "name"):
            if d.get(k) and (k == "id" or tag == "a"):
                self.ids.add(d[k])
        if "autoplay" in d:
            self.autoplay.append(tag)
        if d.get("preload") == "auto":
            self.preload_auto += 1
        for k in ("href", "src", "poster"):
            if d.get(k):
                self.refs.append((tag, k, d[k]))
        if d.get("srcset"):
            for part in d["srcset"].split(","):
                if part.strip():
                    self.refs.append((tag, "srcset", part.strip().split()[0]))


def scan(path, cache):
    if path not in cache:
        s = Scan()
        s.feed(path.read_text(encoding="utf-8", errors="replace"))
        cache[path] = s
    return cache[path]


def browser():
    for b in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        if shutil.which(b):
            return b
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--max-mb", type=float, default=8.0, help="warn above this page weight (default 8 MB)")
    ap.add_argument("--render", help="folder for 1440 and 390 px screenshots, light and dark (headless Chromium), in the stage's out/, e.g. 06-production/out/page-shots")
    ap.add_argument("--height", type=int, default=3000, help="screenshot height in pixels (default 3000)")
    a = ap.parse_args()
    cache, fails, warns = {}, [], []
    for name in a.pages:
        page = Path(name).resolve()
        if not page.is_file():
            print(f"check_pages: {name} not found", file=sys.stderr)
            sys.exit(2)
        s = scan(page, cache)
        img_bytes, videos, local = 0, 0, 0
        for tag, attr, ref in s.refs:
            u = urlsplit(ref)
            if u.scheme == "data":
                if ref.startswith("data:image"):
                    fails.append(f"{name}: a base64 image in <{tag} {attr}>")
                continue
            if u.scheme in ("http", "https") or ref.startswith("//"):
                if not (tag == "a" and attr == "href"):
                    fails.append(f"{name}: <{tag} {attr}> loads from the network: {ref[:80]}")
                continue
            if u.scheme in ("mailto", "tel", "javascript"):
                continue
            if not u.path:
                if u.fragment and unquote(u.fragment) not in s.ids:
                    fails.append(f"{name}: anchor #{u.fragment} names no element")
                continue
            target = (page.parent / unquote(u.path)).resolve()
            local += 1
            if not target.exists():
                fails.append(f"{name}: <{tag} {attr}> {ref} is not on disk")
                continue
            if u.fragment and target.suffix.lower() in (".html", ".htm"):
                if unquote(u.fragment) not in scan(target, cache).ids:
                    fails.append(f"{name}: {ref} names no element in {target.name}")
            if tag == "img":
                img_bytes += target.stat().st_size
            if tag in ("video", "audio", "source"):
                videos += 1
        for t in s.autoplay:
            fails.append(f"{name}: <{t}> has autoplay")
        for q in far_decisions(page.read_text(encoding="utf-8", errors="replace")):
            fails.append(f"{name}: the Decide list names a picture by number: {q}; put the choice next to the picture")
        if s.preload_auto:
            warns.append(f"{name}: {s.preload_auto} element(s) with preload=auto (use metadata or none)")
        mb = (page.stat().st_size + img_bytes) / 1e6
        if mb > a.max_mb:
            warns.append(f"{name}: {mb:.1f} MB with its images, over {a.max_mb:g} MB")
        print(f"{name}: {page.stat().st_size / 1e3:.0f} kB HTML, {img_bytes / 1e6:.1f} MB of images shown, "
              f"{videos} media element(s), {local} local links, {len(s.ids)} ids")
        if a.render:
            b = browser()
            if not b:
                warns.append("no chromium found; render the page by hand at 1440 and 390 px, light and dark")
            else:
                d = Path(a.render)
                d.mkdir(parents=True, exist_ok=True)
                for w in (1440, 390):
                    for scheme, code in (("light", 1), ("dark", 0)):
                        shot = d / f"{page.stem}-{w}-{scheme}.png"
                        subprocess.run([b, "--headless", "--disable-gpu", "--hide-scrollbars", "--mute-audio",
                                        f"--blink-settings=preferredColorScheme={code}",
                                        "--virtual-time-budget=8000",
                                        f"--window-size={w},{a.height}", f"--screenshot={shot}", page.as_uri()],
                                       capture_output=True, timeout=120)
                        print(f"  rendered {shot}" if shot.exists() else f"  render failed at {w} px {scheme}")
    for w in warns:
        print("WARN " + w)
    for f in fails:
        print("FAIL " + f)
    print("page check " + ("failed" if fails else "passed") + f": {len(a.pages)} page(s), {len(fails)} failure(s), {len(warns)} warning(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
