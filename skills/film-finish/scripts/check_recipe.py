#!/usr/bin/env python3
"""check_recipe: check a finished film's recipe and production journal before anyone sees them.

  python3 check_recipe.py [RECIPE_DIR] [--slug SLUG] [--journal-md 13-final/PRODUCTION-JOURNAL.md] [--code]
                          [--no-pdf] [--json OUT.json]

RECIPE_DIR holds <slug>-recipe.html and <slug>-production-journal.html (and their PDFs, and img/). Without it,
run from the film's root, it is the project layout's recipe folder: project.json "paths" "recipe" when set,
otherwise 13-final/recipe (film-project's references/layout.md). The Markdown journal is
13-final/PRODUCTION-JOURNAL.md, and its image paths are read relative to its own folder (recipe/img/...).
Without --slug, the one *-recipe.html in the folder names it.

Failures (exit 1):
  text       an em-dash (the character or its HTML entity), a home-folder path (one under the home, Users or ~ prefix),
             a file:// link, an email address, a key-like string, or a template placeholder left in ({{ }}),
             in the recipe, the journal or the journal's Markdown.
  headings   the recipe's numbered sections: Overview, Writing, Look development, Video, Lip sync (or "The code
             build" / "The build"), Edit and graphics, Hand fixes, Shot table, Learnings, plus a cover section with
             the title and a still. --code (a code-made film) drops Look development and Video. A film with
             neither lip sync nor a code build may give section 6 its own name (one section between Video and
             Edit and graphics is accepted, with a warning). The overview must
             carry the pipeline diagram (an inline svg) and a table; the shot table must carry thumbnails.
             The journal: The steps (a numbered list, each step with a "Tool:" line), Tools and what they made,
             What we fixed by hand, Learnings. The Markdown journal: a tools table, a hand-fix heading, Learnings.
  images     every image the pages and the Markdown use is a local JPEG file (checked by its bytes, not its
             name) no wider than 1200 px; no remote or data: images.
  pdf        <slug>-recipe.pdf under 7.5 MB and <slug>-production-journal.pdf under 7.9 MB (1 MB = 1,000,000
             bytes). --no-pdf skips this while the HTML is still being written.
Warnings (printed, exit unchanged): marketing words (outside the verbatim .prompt blocks), a Markdown journal
without numbered steps, an en-dash.

What it cannot check: that every fact is true. Read every claim against the project's files, and look at the
rendered pages (build_pdf.sh --pages). Run on the recipes of films 1 to 5 in November 2026, it found two images
wider than 1200 px and one Markdown journal without its tools table. Standard library only. Exit 0 clean, 1 on a failure, 2 on a usage error.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser
from pathlib import Path

RECIPE_LIMIT, JOURNAL_LIMIT, MAX_W = 7_500_000, 7_900_000, 1200
TEXT_RULES = [
    ("em-dash", re.compile(r"\u2014|&mdash;|&#8212;|&#x2014;", re.I)),
    ("home path", re.compile(r"/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+|(?<![\w.])~/[A-Za-z0-9_.-]")),
    ("file link", re.compile(r"file://", re.I)),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|org|net|io|ai|dev|app|co|me|ua|uk|de|fr)\b")),
    ("key-like string", re.compile(r"\b(?:sk|pk|hf|ghp|xox[bp])[-_][A-Za-z0-9_-]{20,}|Bearer [A-Za-z0-9_.-]{20,}")),
    ("placeholder", re.compile(r"\{\{[^}]*\}\}")),
]
WARN_RULES = [
    ("marketing word", re.compile(r"\b(stunning|breathtaking|revolutionary|game[- ]chang\w*|cutting[- ]edge|seamless\w*|"
                                  r"jaw[- ]dropping|mind[- ]blowing|world[- ]class|unleash\w*|epic)\b", re.I)),
    ("en-dash", re.compile(r"\u2013|&ndash;", re.I)),
]
RECIPE_SECTIONS = [("Overview",), ("Writing",), ("Look development",), ("Video",),
                   ("Lip sync", "The code build", "The build", "Code build"), ("Edit and graphics",),
                   ("Hand fixes",), ("Shot table",), ("Learnings",)]
JOURNAL_SECTIONS = ["The steps", "Tools and what they made", "What we fixed by hand", "Learnings"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1, self.h2, self.imgs, self.stack = [], [], [], []
        self.cur = None
        self.cover = {"seen": False, "img": False, "h1": False}
        self.in_cover = 0
        self.depth = 0
        self.sections = []  # (h2 text, has svg, has table, has img)
        self.steps_ol = False
        self.step_items = []
        self.in_steps = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "section":
            self.depth += 1
            if "cover" in cls:
                self.cover["seen"] = True
                self.in_cover = self.depth
        if tag in ("h1", "h2"):
            self.cur = [tag, ""]
            if tag == "h1" and self.in_cover:
                self.cover["h1"] = True
        if tag == "img":
            self.imgs.append(a.get("src") or "")
            if self.in_cover:
                self.cover["img"] = True
            if self.sections:
                self.sections[-1][3] = True
        if tag == "svg" and self.sections:
            self.sections[-1][1] = True
        if tag == "table" and self.sections:
            self.sections[-1][2] = True
        if tag == "ol" and "steps" in cls:
            self.steps_ol = True
            self.in_steps = 1
        elif tag == "ol" and self.in_steps:
            self.in_steps += 1
        if tag == "li" and self.in_steps == 1:
            self.step_items.append("")

    def handle_endtag(self, tag):
        if self.cur and tag == self.cur[0]:
            text = " ".join(self.cur[1].split())
            (self.h1 if tag == "h1" else self.h2).append(text)
            if tag == "h2":
                self.sections.append([text, False, False, False])
            self.cur = None
        if tag == "section":
            if self.in_cover == self.depth:
                self.in_cover = 0
            self.depth -= 1
        if tag == "ol" and self.in_steps:
            self.in_steps -= 1

    def handle_data(self, data):
        if self.cur:
            self.cur[1] += data
        if self.in_steps and self.step_items:
            self.step_items[-1] += data


def jpeg_width(path):
    """Width of a baseline or progressive JPEG from its SOF marker; None when the bytes are not a JPEG."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
            i += 1 if marker == 0xFF else 2
            continue
        seg = int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return int.from_bytes(data[i + 7:i + 9], "big")
        if marker == 0xDA:
            return None
        i += 2 + seg
    return None


def layout_path(key, default):
    """A folder of the project layout: project.json "paths" in the current folder over the standard's default."""
    try:
        with open("project.json", encoding="utf-8") as f:
            value = (json.load(f).get("paths") or {}).get(key)
        if isinstance(value, str) and value:
            return value
    except (OSError, ValueError, AttributeError):
        pass
    return default


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recipe_dir", nargs="?", default=None,
                    help="the recipe folder (default: project.json paths.recipe, else 13-final/recipe)")
    ap.add_argument("--slug")
    ap.add_argument("--journal-md", help="the Markdown journal, in the layout 13-final/PRODUCTION-JOURNAL.md")
    ap.add_argument("--code", action="store_true", help="a code-made film: no Look development or Video section")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    d = Path(a.recipe_dir or layout_path("recipe", "13-final/recipe"))
    if not d.is_dir():
        print(f"check_recipe: no folder {d}", file=sys.stderr)
        sys.exit(2)
    slug = a.slug
    if not slug:
        found = sorted(d.glob("*-recipe.html"))
        if len(found) != 1:
            print(f"check_recipe: give --slug ({len(found)} *-recipe.html files in {d})", file=sys.stderr)
            sys.exit(2)
        slug = found[0].name[:-len("-recipe.html")]
    recipe, journal = d / f"{slug}-recipe.html", d / f"{slug}-production-journal.html"
    md = Path(a.journal_md) if a.journal_md else None
    fails, warns = [], []

    def fail(where, msg):
        fails.append(f"{where}: {msg}")

    def warn(where, msg):
        warns.append(f"{where}: {msg}")

    for p in [recipe, journal] + ([md] if md else []):
        if not p.is_file():
            fail(p.name, "missing")
    if fails:
        for f in fails:
            print("FAIL", f)
        sys.exit(1)

    def text_checks(path):
        built = re.search(r'<meta name="built" content="([^"]*)">', path.read_text(encoding="utf-8"))
        if not built or not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} PT", built.group(1)):
            fail(path.name, "no build stamp <meta name=\"built\" content=\"YYYY-MM-DD HH:MM PT\"> (date and time)")
        elif "built " + built.group(1) not in re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8")):
            fail(path.name, "the build stamp is not printed on the page ('built YYYY-MM-DD HH:MM PT' under the title)")
        in_prompt = False
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for what, pat in TEXT_RULES:
                m = pat.search(line)
                if m:
                    fail(f"{path.name}:{n}", what)
            # Prompts are quoted verbatim, so a marketing word inside a .prompt block is the prompt's, not the page's.
            prose, rest = "", line
            while rest:
                if in_prompt:
                    end = rest.find("</p></div>")
                    if end < 0:
                        rest = ""
                    else:
                        rest, in_prompt = rest[end + len("</p></div>"):], False
                else:
                    start = rest.find('<div class="prompt">')
                    if start < 0:
                        prose, rest = prose + rest, ""
                    else:
                        prose, rest, in_prompt = prose + rest[:start], rest[start:], True
            for what, pat in WARN_RULES:
                m = pat.search(prose)
                if m:
                    warn(f"{path.name}:{n}", f"{what}: {m.group(0)}")

    def image_checks(path, srcs):
        for src in srcs:
            if re.match(r"(?i)https?:|//", src):
                fail(path.name, "remote image")
                continue
            if src.lower().startswith("data:"):
                fail(path.name, "data: image (use a JPEG file in img/)")
                continue
            f = (path.parent / src.split("#")[0].split("?")[0]).resolve()
            if not f.is_relative_to((d / "img").resolve()) or Path(src).is_absolute():
                fail(path.name, "image outside the recipe img folder or absolute path")
                continue
            if not f.is_file():
                fail(path.name, f"image not found: {src}")
                continue
            w = jpeg_width(f)
            if w is None:
                fail(path.name, f"not a JPEG: {src}")
            elif w > MAX_W:
                fail(path.name, f"{src} is {w} px wide (at most {MAX_W})")

    def h2_norm(t):
        return re.sub(r"^\d+\s*", "", t).strip().lower()

    # Recipe
    text_checks(recipe)
    rp = Page()
    rp.feed(recipe.read_text(encoding="utf-8"))
    if not (rp.cover["seen"] and rp.cover["h1"] and rp.cover["img"]):
        fail(recipe.name, "no cover section with the title (h1) and a still")
    heads = [h2_norm(s[0]) for s in rp.sections]
    need = [s for s in RECIPE_SECTIONS if not (a.code and s[0] in ("Look development", "Video"))]
    last = -1
    for alts in need:
        idx = next((i for i, h in enumerate(heads) if any(h.startswith(x.lower()) for x in alts)), None)
        if idx is None and alts[0] == "Lip sync":
            # A film with no lip sync and no code build may name section 6 for what it did instead (film 4: "Real
            # material, mattes and fitted glass"): accept one section between Video and Edit and graphics, and say so.
            v = next((i for i, h in enumerate(heads) if h.startswith("video")), None)
            e = next((i for i, h in enumerate(heads) if h.startswith("edit and graphics")), None)
            if v is not None and e is not None and e - v == 2:
                idx = v + 1
                warn(recipe.name, f"section 6 is '{heads[idx]}', not Lip sync or The code build: fine only "
                                  "when the film has neither")
        if idx is None:
            fail(recipe.name, f"no section '{' / '.join(alts)}'")
            continue
        if idx < last:
            warn(recipe.name, f"section '{alts[0]}' is out of order")
        last = max(last, idx)
        sec = rp.sections[idx]
        if alts[0] == "Overview" and not (sec[1] and sec[2]):
            fail(recipe.name, "the overview needs the pipeline diagram (inline svg) and the tools table")
        if alts[0] == "Shot table" and not (sec[2] and sec[3]):
            fail(recipe.name, "the shot table needs a table with thumbnails")
    image_checks(recipe, rp.imgs)

    # Journal (HTML)
    text_checks(journal)
    jp = Page()
    jp.feed(journal.read_text(encoding="utf-8"))
    jheads = [h2_norm(h) for h in jp.h2]
    for s in JOURNAL_SECTIONS:
        if not any(h.startswith(s.lower()) for h in jheads):
            fail(journal.name, f"no section '{s}'")
    if not jp.steps_ol or not jp.step_items:
        fail(journal.name, "the steps are not a numbered list (ol class=\"steps\")")
    else:
        missing = [i + 1 for i, t in enumerate(jp.step_items) if "Tool:" not in t]
        if missing:
            fail(journal.name, f"steps without a 'Tool:' line: {missing[:12]}")
    image_checks(journal, jp.imgs)

    # Journal (Markdown)
    if md:
        text_checks(md)
        t = md.read_text(encoding="utf-8")
        if not re.search(r"^\|\s*Tool\s*\|", t, re.M):
            fail(md.name, "no tools table (a row starting '| Tool |')")
        if not re.search(r"^#+ .*fixed by hand", t, re.M | re.I):
            fail(md.name, "no 'fixed by hand' heading")
        if not re.search(r"^#+ .*Learnings", t, re.M | re.I):
            fail(md.name, "no 'Learnings' heading")
        if not re.search(r"^\d+\. .*\n?.*Tool:", t, re.M):
            warn(md.name, "no numbered steps with a 'Tool:' line (the approved format has them)")
        srcs = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", t)
        image_checks(md, srcs)

    # PDFs
    if not a.no_pdf:
        for pdf, limit in ((d / f"{slug}-recipe.pdf", RECIPE_LIMIT), (d / f"{slug}-production-journal.pdf", JOURNAL_LIMIT)):
            if not pdf.is_file():
                fail(pdf.name, "missing (build it with build_pdf.sh, or pass --no-pdf)")
            else:
                size = pdf.stat().st_size
                if size >= limit:
                    fail(pdf.name, f"{size / 1e6:.2f} MB, limit {limit / 1e6} MB")
                else:
                    print(f"ok   {pdf.name}: {size / 1e6:.2f} MB (limit {limit / 1e6} MB)")
                html = pdf.with_suffix(".html")
                if html.is_file() and html.stat().st_mtime > pdf.stat().st_mtime + 1:
                    warn(pdf.name, "older than its HTML: build it again")

    print(f"recipe: {len(rp.sections)} sections, {len(rp.imgs)} images; journal: {len(jp.step_items)} steps, {len(jp.imgs)} images")
    for w in warns:
        print("warn", w)
    for f in fails:
        print("FAIL", f)
    print("PASS" if not fails else f"FAIL ({len(fails)})")
    if a.json:
        tmp = a.json + ".part"
        with open(tmp, "w") as fh:
            json.dump({"slug": slug, "fails": fails, "warnings": warns, "pass": not fails}, fh, indent=1)
        os.replace(tmp, a.json)
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
