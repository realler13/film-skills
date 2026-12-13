#!/usr/bin/env python3
"""Check a film project's stage gates G0 to G13 and say what comes next.

Reads project.json, DECISIONS.md and the files on disk, each found through the folder standard (film_layout.py:
templates/layout.json, overridden by project.json "paths"). Every gate also runs check_layout.py: a layout
violation (a folder outside the standard, a missing stage folder, media outside out/ or media/) keeps every gate
open until it is fixed or listed under Deviations in LAYOUT.md.

For each gate it checks that the gate's files exist, are not still a template (a Markdown file with a
"<!-- template:" line, a JSON file with a "_template" key), parse when they are JSON, and that every hash listed
matches; then the gate's own checks (the shot list checker, the package check, sheet and frame hashes, the take
plan, the code pieces' determinism records, the final files). A gate from G1 to G12 also needs its director
checkpoint (C1 to C12) answered in a row of the DECISIONS.md table; G0 and G13 have none. A gate counts as passed
only when every gate before it has passed.

The package check at G4 folds in film 7's model-book check: every local link and anchor in the package documents
and pages resolves, every catalog entry has its article in 06-production/MODEL-BOOK.md and the book is current,
every set has four wall descriptions, every shot has a card in 06-production/pages/PRODUCTION.html, the shot rows
match 06-production/SHOT-LIST.md, and the attachment rules hold. From G5 every sheet and wall view exists and
matches its SHA-256; from G6 every planned first frame exists (size checked for PNG files) and matches its SHA-256, and
08-frames/picks.json matches its files.

The skills sweep (check_skills.py). At G4, in every variant, 06-production/skills-map.json must be current: every
shot and stage mapped to a skill, a tool or reference that exists, and an agent; every gap ("no skill: new method")
searched for in earlier films and approved by the director; the skills check recorded as passed; and the treatment,
working treatment, shot list and shot inputs unchanged since the sweep. Re-run the sweep after any material change.

Blockouts (film-blockout). At G4 every active catalog set with shots is listed by the "sets" of a location in
06-production/blockouts/<L##>/<L##>.json, or carries "noBlockout": "<reason>" (a one-shot insert with no room
around it), and once any location exists the camera review page 06-production/pages/locations.html exists. At G6,
and before every first-frame batch (--before-frames), film-blockout's check_cameras.py must pass: no still of a
shot whose place has a blockout without a camera the director approved on that page and a fresh guide render, and
(--before-frames) the still's card names that guide render. At G7, before any video take, the same gate runs with
--cards over every shot: a shot in a built set, Omni ingredients included, has its approved camera, a fresh guide
render and the guide attached to its card, unless the row carries "guideWaived": "<the director's words, date>"
(director, 13 Dec 2026). The
script is found in project.json "blockout.scripts", then src/blockouts/, then the film-blockout skill installed
beside this one.

Variants follow project.json "variant": generated (default), code-only (G5 to G7 become build and review gates),
documentary (shot data with provenance; G5 to G7 apply only when "generatedShots" is true).

Prints one line per gate, the problems under each failing gate, the next gate and what the director owes, and the
project's counts beside film 7's (a reference depth, not a quota).

  --require G4    exit 1 unless G0 to G4 all pass (other skills' tools call this before generating)
  --before-frames S070 S080
                  the gate before a first-frame batch: exit 1 unless G0 to G5 pass and the camera gate
                  (check_cameras.py --ids) passes for these shots
  --record        write today's date into project.json "gates" for gates that pass and have no date yet
                  (written beside the file and renamed into place)
  --json          print the result as JSON instead of text

Exit 0 when the report ran (and, with --require, the gate passed); 1 when --require fails; 2 on a usage error.
Standard library; imports film_layout.py, check_layout.py, check_shot_list.py, build_model_book.py and
attachments.py from its own folder.

Examples:
  check_gates.py .
  check_gates.py . --require G4 && <generate>
  check_gates.py . --before-frames H010 H020 H030  # before issuing the director’s cards
  check_gates.py new-film --record
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import struct
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import attachments  # noqa: E402
import build_model_book  # noqa: E402
import check_layout  # noqa: E402
import check_shot_list  # noqa: E402
import check_skills  # noqa: E402
import film_layout  # noqa: E402

GATE_NAMES = {
    "G0": "Brief", "G1": "Words and treatment", "G2": "Song chosen by ear", "G3": "Scenario, research, shot list",
    "G4": "The package (no generation before it)", "G5": "Sheets, props and sets", "G6": "First frames",
    "G7": "Take plan and budget", "G8": "Rough cut at cut size", "G9": "Motion pass and review rounds",
    "G10": "Upscale and master", "G11": "Final package", "G12": "Shorts plan", "G13": "Posting as drafts",
}
CODE_NAMES = {"G5": "Build brief and data", "G6": "First sequence built and reviewed",
              "G7": "Full build, determinism checked"}
CHECKPOINT = {f"G{n}": f"C{n}" for n in range(1, 13)}
OWES = {
    "C1": "C1: words and treatment approved; confirm the music supplier, rounds and billing before generation",
    "C2": "C2: the take chosen by ear",
    "C3": "C3: scenario, research and the listening checks answered",
    "C4": "C4: the package approved, faces, casting and look decided, and the scope of sheet round 1",
    "C5": "C5: sheets and cameras approved, first-frame scope agreed",
    "C6": "C6: the board of first frames (one review once every frame is done is allowed)",
    "C7": "C7: the take plan and an explicit yes with a number for each credit-billed supplier",
    "C8": "C8: the rough cut",
    "C9": "C9: each review round answered and no remaining notes",
    "C10": "C10: final cut, native plan and any upscale spend (MAX_CREDITS)",
    "C11": "C11: the final package and release slot",
    "C12": "C12: the Shorts plan (real footage or generated, formats)",
}
FILM7 = [("master seconds", "178.8"), ("shots", "90"), ("active cast sheets", "41"), ("active props", "66"),
         ("active sets", "30"), ("set wall views", "120 (4 per set)"), ("graphics layers", "11")]


class Ctx:
    def __init__(self, root):
        self.root = Path(root)
        self.pj = json.loads((self.root / "project.json").read_text(encoding="utf-8"))
        self.variant = self.pj.get("variant", "generated")
        self.kind = self.pj.get("kind", "sung")
        self.lp = film_layout.Paths(self.root)
        self._json = {}
        self.rows = self._decisions()

    def p(self, rel):
        return self.root / rel

    def k(self, key, **fmt):
        """A path from the folder standard, relative to the root."""
        return self.lp.rel(key, **fmt)

    def json(self, rel):
        if rel not in self._json:
            self._json[rel] = json.loads(self.p(rel).read_text(encoding="utf-8"))
        return self._json[rel]

    def _decisions(self):
        f = self.p(self.lp.rel("decisions"))
        rows = []
        if not f.is_file():
            return rows
        for line in f.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s.startswith("|") or re.match(r"^\|\s*:?-{2,}", s):
                continue
            cells = [c.strip() for c in s[1:].removesuffix("|").split("|")]
            if len(cells) >= 5 and cells[0].lower() != "date":
                rows.append(cells)
        return rows

    def answered(self, pattern):
        rx = re.compile(pattern, re.I)
        # A new request about the same decision can supersede an earlier approval.
        # Other questions on the same topic may coexist, so check the latest matching row.
        row = next((r for r in reversed(self.rows) if rx.search(r[1])), None)
        return bool(row and row[4] and not re.fullmatch(
            r"[-?. ]+|<[^>]*>|\(?\s*(?:pending|awaiting\b.*|tbd|unanswered)\s*\)?", row[4], re.I))


PROVENANCE = ("archive", "interview", "photo-move", "generated-broll", "reconstruction", "graphic")   # as film-director check_provenance.py


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def placeholder(path):
    if path.suffix == ".json":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            return False
        if isinstance(data, dict):
            return "_template" in data
        if isinstance(data, list):
            return any(isinstance(x, dict) and "_template" in x for x in data)
        return False
    try:
        return "<!-- template:" in path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def need(ctx, rels):
    probs = []
    for rel in rels:
        if any(ch in rel for ch in "*?["):
            if not glob.glob(str(ctx.p(rel)), recursive=True):
                probs.append(f"missing: nothing matches {rel}")
            continue
        f = ctx.p(rel)
        if not f.exists():
            probs.append(f"missing: {rel}")
            continue
        if f.is_dir():
            if not any(f.iterdir()):
                probs.append(f"empty folder: {rel}")
            continue
        if f.suffix == ".json":
            try:
                json.loads(f.read_text(encoding="utf-8"))
            except ValueError as e:
                probs.append(f"not valid JSON: {rel}: {e}")
                continue
        if placeholder(f):
            probs.append(f"still the template: {rel}")
    return probs


# ---------- checks (each returns a list of problems) ----------

def c_project(ctx):
    probs = [f"project.json: {k} not set" for k in ("title", "slug", "fps") if not ctx.pj.get(k)]
    for rel, digest in (ctx.pj.get("hashes") or {}).items():
        f = ctx.p(rel)
        if not f.is_file():
            probs.append(f"hashes: {rel} is missing")
        elif sha256(f) != digest:
            probs.append(f"hashes: {rel} does not match its SHA-256 in project.json")
    return probs


def attr_values(name, html, empty=False):
    """Values of an HTML attribute in double or single quotes (film-books pages use both)."""
    q = "*" if empty else "+"
    return [a or b for a, b in re.findall(rf"""\b{name}=(?:"([^"]{q})"|'([^']{q})')""", html)]


def c_spaces(ctx):
    """The spaces are a section of PRODUCTION.html (film-books builds it there) or a page of their own."""
    if ctx.p(ctx.k("spacesPage")).is_file():
        return []
    try:
        page = ctx.p(ctx.k("productionPage")).read_text(encoding="utf-8")
    except OSError:
        return []   # the missing production page is reported on its own
    return [] if "spaces" in attr_values("id", page) else [
        f"no spaces: neither {ctx.k('spacesPage')} nor a section id=spaces in {ctx.k('productionPage')}"]


def c_music_yes(ctx):
    if ctx.kind != "sung":
        return []
    supplier = str((ctx.pj.get("song") or {}).get("supplier") or "Suno").strip()
    if not supplier or not ctx.answered(r"\b" + re.escape(supplier) + r"\b"):
        return [f"DECISIONS.md needs an answer about {supplier or 'the song supplier'} before the round (scope and billing)"]
    return []


def c_song(ctx):
    s = ctx.pj.get("song") or {}
    if not s.get("file"):
        return ["project.json song.file is not set"]
    f = ctx.p(s["file"])
    if not f.is_file():
        return [f"the master {s['file']} is missing"]
    if not s.get("sha256"):
        return ["project.json song.sha256 is not set"]
    if sha256(f) != s["sha256"]:
        return [f"the master {s['file']} does not match song.sha256 (it must never be edited or re-encoded)"]
    return []


def c_cues(ctx):
    probs = []
    digest = (ctx.pj.get("song") or {}).get("sha256")
    cues = ctx.p(ctx.k("cues"))
    if digest and cues.is_file() and digest not in cues.read_text(encoding="utf-8"):
        probs.append(f"{ctx.k('cues')} does not print the master's SHA-256")
    if not ctx.pj.get("frames"):
        probs.append("project.json frames is not set (the exclusive end frame of the master)")
    return probs


def c_shot_list(ctx):
    try:
        fails, lines = check_shot_list.run(ctx.root)
    except (check_shot_list.ParseError, OSError, ValueError) as e:
        return [f"check_shot_list: {e}"]
    return [f"check_shot_list: {l[2:]}" for l in lines if l.startswith("- **FAIL")] if fails else []


def active(ctx, group):
    return [i for i in (ctx.json(ctx.k("catalog")).get(group) or []) if not i.get("retired")]


def c_catalog(ctx):
    probs = []
    cat = ctx.json(ctx.k("catalog"))
    for key in ("cast", "props", "sets", "graphics"):
        if key not in cat:
            probs.append(f"catalog.json has no '{key}' list")
    seen = set()
    for group in ("cast", "looks", "props", "sets", "graphics"):
        for it in cat.get(group) or []:
            if it.get("id") in seen:
                probs.append(f"catalog: duplicate id {it.get('id')}")
            seen.add(it.get("id"))
            if group == "graphics":
                if not it.get("name") or not it.get("placement"):
                    probs.append(f"catalog: graphics {it.get('id')} needs a name and a placement")
                continue
            if it.get("retired"):
                continue
            if not it.get("size") or not it.get("description"):
                probs.append(f"catalog: {it.get('id')} needs a size and a description")
            if group == "sets" and set((it.get("walls") or {})) != set("NESW"):
                probs.append(f"catalog: set {it.get('id')} needs four wall descriptions N, E, S, W")
    return probs


def c_book(ctx):
    cat = ctx.json(ctx.k("catalog"))
    book = ctx.k("modelBookMd")
    want = build_model_book.render(cat, ctx.root, book, ctx.k("catalog"))
    have = ctx.p(book).read_text(encoding="utf-8")
    probs = [] if want == have else [f"{book} is stale or hand-edited: rebuild it with build_model_book.py"]
    for group in ("cast", "looks", "props", "sets"):
        for it in active(ctx, group):
            if f"### {it['id']} · " not in have:
                probs.append(f"{book} has no article for {it['id']}")
    return probs


def shot_rows(ctx):
    rows = ctx.json(ctx.k("shotInputs"))
    return rows.get("shots", []) if isinstance(rows, dict) else rows


def c_rows_match(ctx):
    try:
        _, shots = check_shot_list.read_shots(ctx.p(ctx.k("shotList")).read_text(encoding="utf-8"))
    except check_shot_list.ParseError as e:
        return [f"{ctx.k('shotList')}: {e}"]
    rows = {r.get("id"): r for r in shot_rows(ctx)}
    probs = []
    for s in shots:
        r = rows.pop(s["id"], None)
        if r is None:
            probs.append(f"shot-inputs.json has no row for {s['id']}")
        elif (r.get("start"), r.get("end")) != (s["in"], s["out"]):
            probs.append(f"{s['id']}: shot-inputs frames {r.get('start')}-{r.get('end')} differ from the shot list "
                         f"{s['in']}-{s['out']}")
        elif not r.get("post") and r.get("post") != "":
            probs.append(f"{s['id']}: the row has no post note (write an empty string when nothing is drawn in post)")
    probs += [f"shot-inputs.json row {k} is not in SHOT-LIST.md" for k in rows]
    return probs


def c_attach(ctx, require_files=False):
    try:
        _, errors, _ = attachments.resolve_all(ctx.root, require_files=require_files)
    except (OSError, ValueError, KeyError) as e:
        return [f"attachments: {e}"]
    return [f"attachments: {e}" for e in errors]


def slug(heading):
    h = heading.strip().lstrip("#").strip().lower()
    h = "".join(ch for ch in h if ch.isalnum() or ch in " -_")
    return h.replace(" ", "-")


def anchors_of(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".html":
        return set(attr_values("id", text)) | set(attr_values("name", text))
    out = set()
    for line in text.splitlines():
        if line.startswith("#"):
            out.add(slug(line))
    out |= set(attr_values("id", text))
    return out


def c_links(ctx, rels):
    probs = []
    for rel in rels:
        f = ctx.p(rel)
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix == ".html":
            refs = attr_values("href", text, empty=True) + attr_values("src", text, empty=True)
        else:
            refs = re.findall(r"\]\(([^)\s]+)\)", text)
        for ref in refs:
            if re.match(r"^[a-z][a-z0-9+.-]*:", ref, re.I) or ref.startswith("//"):
                continue
            path, _, frag = ref.partition("#")
            dest = (f.parent / path).resolve() if path else f.resolve()
            if not dest.exists():
                probs.append(f"{rel}: broken link {ref}")
            elif frag and dest.is_file() and dest.suffix in (".md", ".html") and frag not in anchors_of(dest):
                probs.append(f"{rel}: missing anchor {ref}")
    return probs


def c_storyboard(ctx):
    """G4: the storyboard has a proper drawn panel per shot (director, 12 Dec 2026: "I want to have a correct
    storyboard, a good one where I understand what's happening"); film-books' build_book.py panel check."""
    kit = Path(__file__).resolve().parents[2] / "film-books" / "scripts"
    sys.path.insert(0, str(kit))
    try:
        from build_book import panel_problems
    except ImportError as e:
        return [f"the storyboard check needs film-books beside film-project ({e})"]
    try:
        data = ctx.json(ctx.k("storyboardBook"))
    except (OSError, ValueError) as e:
        return [f"{ctx.k('storyboardBook')}: {e}"]
    shots = [s for s in data.get("shots", []) if isinstance(s, dict) and not s.get("_template")]
    if not shots:
        return [f"{ctx.k('storyboardBook')}: no shots"]
    probs = []
    for s in shots:
        probs += panel_problems(s, ctx.p)
    return probs


def c_cards(ctx):
    page = ctx.p(ctx.k("productionPage")).read_text(encoding="utf-8", errors="replace")
    ids = attr_values("id", page)
    probs = []
    for r in shot_rows(ctx):
        sid = r.get("id", "")
        if not any(re.search(r"(?<![A-Za-z0-9])" + re.escape(sid) + r"(?![0-9])", i) for i in ids):
            probs.append(f"{ctx.k('productionPage')} has no card (an element id containing {sid}) for {sid}")
    return probs


def c_package_decisions(ctx):
    return [] if ctx.answered(r"face|casting|look") else [
        "DECISIONS.md has no answered row on faces, casting or look (decided before any sheet)"]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def c_sheets(ctx):
    probs = []
    for group in ("cast", "looks", "props", "sets"):
        for it in active(ctx, group):
            rel = build_model_book.sheet_path(group, it, ctx.root)
            f = ctx.p(rel)
            if it.get("pending"):
                probs.append(f"{it['id']} is still pending (sheet not made)")
            elif not f.is_file():
                probs.append(f"{it['id']}: sheet {rel} is missing")
            elif not it.get("sha256"):
                probs.append(f"{it['id']}: no sha256 recorded for {rel}")
            elif sha256(f) != it["sha256"]:
                probs.append(f"{it['id']}: {rel} does not match its sha256 (a pick was overwritten?)")
            if group == "sets":
                for d in "NESW":
                    wp = build_model_book.wall_path(it, d, ctx.root)
                    if not ctx.p(wp).is_file():
                        probs.append(f"{it['id']}: wall view {wp} is missing")
    return probs + c_attach(ctx, require_files=True)


def c_frames(ctx):
    probs = []
    want = tuple(int(x) for x in (ctx.pj.get("resolution") or {}).get("stills", "1920x1080").split("x"))
    for r in shot_rows(ctx):
        if r.get("stillPlanned") is False:
            continue
        still = r.get("still") or {}
        rel = still.get("file") or ctx.k("firstFramePattern", id=r.get("id"))
        f = ctx.p(rel)
        if not f.is_file():
            probs.append(f"{r.get('id')}: first frame {rel} is missing")
            continue
        size = png_size(f)
        if size is not None and size != want:
            probs.append(f"{r.get('id')}: {rel} is {size[0]}x{size[1]}, planned {want[0]}x{want[1]}")
        if not still.get("sha256"):
            probs.append(f"{r.get('id')}: no still.sha256 recorded")
        elif sha256(f) != still["sha256"]:
            probs.append(f"{r.get('id')}: {rel} does not match still.sha256")
    for picks in [p for p in [ctx.p(ctx.k("framePicks"))] if p.is_file()]:
        try:
            data = json.loads(picks.read_text(encoding="utf-8"))
        except ValueError as e:
            probs.append(f"{picks.relative_to(ctx.root)}: {e}")
            continue
        if isinstance(data, dict) and isinstance(data.get("picks"), (list, dict)):
            data = data["picks"]   # film-stills writes {"picks": ...}; read both shapes
        for key, entry in (data.items() if isinstance(data, dict) else enumerate(data)):
            if not isinstance(entry, dict) or "file" not in entry:
                continue
            if "sha256" not in entry:
                probs.append(f"{picks.relative_to(ctx.root)} {key}: {entry['file']} has no sha256")
                continue
            cands = [ctx.p(entry["file"]), picks.parent / entry["file"]]
            f = next((c for c in cands if c.is_file()), None)
            if f is None:
                probs.append(f"{picks.relative_to(ctx.root)} {key}: {entry['file']} is missing")
            elif sha256(f) != entry["sha256"]:
                probs.append(f"{picks.relative_to(ctx.root)} {key}: {entry['file']} does not match its sha256")
    return probs


def c_takes(ctx):
    probs, suppliers = [], set()
    for r in shot_rows(ctx):
        t = r.get("take")
        if not isinstance(t, dict) or not t:
            probs.append(f"{r.get('id')}: no take object (film-motion writes it; zero tries is a valid plan)")
        else:
            if t.get("supplier"):
                suppliers.add(str(t["supplier"]).lower())
    budget = ctx.pj.get("budget") or {}
    for s in sorted(suppliers):
        if s in ("code", "reuse", "local", "none"):
            continue
        b = budget.get(s)
        if b is None:
            probs.append(f"project.json budget has no entry for supplier {s}")
        elif not b.get("approved"):
            probs.append(f"budget.{s}.approved is empty: the yes with a number comes before any take")
    return probs


def c_code(ctx):
    probs = []
    for piece in ctx.pj.get("codePieces") or []:
        pid = piece.get("id", "?")
        if piece.get("path") and not ctx.p(piece["path"]).exists():
            probs.append(f"code piece {pid}: {piece['path']} is missing")
        rec = piece.get("determinismCheck")
        if not rec:
            probs.append(f"code piece {pid}: no determinismCheck record (film-code's frame-hash check)")
        elif not ctx.p(rec).is_file():
            probs.append(f"code piece {pid}: determinism record {rec} is missing")
    return probs


def c_code_pieces_exist(ctx):
    return [] if ctx.pj.get("codePieces") else ["project.json codePieces is empty"]


def c_master(ctx):
    fin = ctx.pj.get("finish") or {}
    probs = []
    if not fin.get("master"):
        return ["project.json finish.master is not set"]
    f = ctx.p(fin["master"])
    if not f.is_file():
        probs.append(f"the master {fin['master']} is missing")
    elif not fin.get("masterSha256"):
        probs.append("finish.masterSha256 is not set")
    elif sha256(f) != fin["masterSha256"]:
        probs.append("the master does not match finish.masterSha256")
    if ctx.pj.get("generatedShots", True) and not ((ctx.pj.get("budget") or {}).get("topaz") or {}).get("approved"):
        probs.append("budget.topaz.approved is empty: the upscale yes (MAX_CREDITS) comes before the job")
    return probs


def c_posting(ctx):
    # the drafts and their status live in 15-buffer/posts.json (film-shorts delivery.md), not in the Shorts plan
    f = ctx.p(ctx.k("posts"))
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return [f"{ctx.k('posts')}: {e}"]
    rows = data.get("posts", []) if isinstance(data, dict) else data
    probs = [] if rows else [f"{ctx.k('posts')}: no posts recorded"]
    for r in rows:
        state = str((r or {}).get("status", "")).lower()
        if state not in ("draft", "scheduled", "sent", "director"):
            probs.append(f"post {(r or {}).get('id', '?')}: status is {state or 'empty'} "
                         "(draft, scheduled, sent, or director for the director's own post)")
    return probs


def c_provenance(ctx):
    try:
        data = ctx.json(ctx.k("shots"))
    except (OSError, ValueError) as e:
        return [f"{ctx.k('shots')}: {e}"]
    shots = data.get("shots", []) if isinstance(data, dict) else data   # a list, or {"shots": [...] or {id: {...}}}
    if isinstance(shots, dict):
        shots = [dict(r, id=r.get("id", k)) for k, r in shots.items() if isinstance(r, dict)]
    if not isinstance(shots, list):
        return [f"{ctx.k('shots')}: shots must be a list or an object keyed by id"]
    probs = [f"{ctx.k('shots')}: shot entry {i + 1} is not an object" for i, r in enumerate(shots) if not isinstance(r, dict)]
    rows = [r for r in shots if isinstance(r, dict) and not r.get("_template")]
    if not rows:
        return probs + [f"{ctx.k('shots')}: no shots"]
    blank = lambda v: not str(v or "").strip()   # whitespace is not a label (as check_provenance.py)
    for r in rows:
        if not r.get("provenance"):
            probs.append(f"shot {r.get('id')}: no provenance")
        elif r["provenance"] not in PROVENANCE:
            probs.append(f"shot {r.get('id')}: provenance {r['provenance']!r} is not one of {', '.join(PROVENANCE)}")
        elif r["provenance"] in ("reconstruction", "generated-broll") and blank(r.get("label")):
            probs.append(f"shot {r.get('id')}: generated or reconstructed without a label")
        elif r["provenance"] not in ("reconstruction", "generated-broll", "graphic") and blank(r.get("sourceId")):
            # a drawn graphic has no media source; its dated facts are checked per fact (film-director documentary.md)
            probs.append(f"shot {r.get('id')}: real material without a sourceId")
    return probs


def blockout_locations(ctx):
    """{L##: sets} from 06-production/blockouts/<L##>/<L##>.json (film-blockout's split form)."""
    b = ctx.p(ctx.k("blockouts"))
    out = {}
    if b.is_dir():
        for d in sorted(x for x in b.iterdir() if x.is_dir() and x.name != "out"):
            g = d / f"{d.name}.json"
            if g.is_file():
                try:
                    doc = json.loads(g.read_text(encoding="utf-8"))
                except (OSError, ValueError) as e:
                    raise ValueError(f"cannot read {g.name}: {e}") from e
                if not isinstance(doc, dict):
                    raise ValueError(f"{g.name} is not a JSON object")
                out[d.name] = list(doc.get("sets") or [])
    return out


def c_blockouts(ctx):
    """G4: every set with shots is blocked out, or says why not; the camera review page exists."""
    locs = blockout_locations(ctx)
    covered = {s for sets in locs.values() for s in sets}
    probs = []
    for st in active(ctx, "sets"):
        if st.get("shots") and st.get("id") not in covered and not st.get("noBlockout"):
            probs.append(f"set {st.get('id')} has {len(st['shots'])} shot{'s' if len(st['shots']) != 1 else ''} and no blockout lists it "
                         f"(film-blockout: add it to a location's sets, or give the catalog entry "
                         f"\"noBlockout\": \"<reason>\")")
    if locs and not ctx.p(ctx.k("locationsPage")).is_file():
        probs.append(f"{ctx.k('locationsPage')} is missing (film-blockout build_page.py)")
    return probs


def find_check_cameras(ctx):
    cands = []
    scripts = (ctx.pj.get("blockout") or {}).get("scripts")
    if scripts:
        cands.append(ctx.p(scripts) / "check_cameras.py")
    cands.append(ctx.p(ctx.k("src")) / "blockouts" / "check_cameras.py")
    cands.append(Path(__file__).resolve().parents[2] / "film-blockout" / "scripts" / "check_cameras.py")
    return next((c for c in cands if c.is_file()), None)


def c_cameras(ctx, ids=None, cards=False):
    """The camera gate: film-blockout's check_cameras.py, run as a separate process (cards: --cards, the guide
    render attached to each card)."""
    key = (tuple(ids or ()), cards)
    cache = ctx.__dict__.setdefault("_cameras", {})
    if key in cache:
        return cache[key]
    try:
        locs = blockout_locations(ctx)
    except ValueError as e:   # an unreadable blockout is reported, never a crash (--before-frames, --json)
        cache[key] = [f"camera gate: {e}"]
        return cache[key]
    if not locs:
        cache[key] = []
        return []
    script = find_check_cameras(ctx)
    if not script:
        probs = ["blockouts exist but film-blockout's check_cameras.py was not found (install film-blockout, "
                 "or set project.json blockout.scripts)"]
    else:
        cmd = ([sys.executable, str(script), str(ctx.root), "--json"] + (["--cards"] if cards else [])
               + (["--ids", *ids] if ids else []))
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        try:
            data = json.loads(r.stdout) if r.returncode in (0, 1) else None
        except ValueError:
            data = None
        if data is None:
            probs = [f"check_cameras.py failed to run (exit {r.returncode}): {(r.stderr or r.stdout).strip()[:300]}"]
        else:
            probs = [f"camera gate: {p.get('shot') or '-'}: {p.get('kind')}: {p.get('why')}"
                     for p in data.get("problems") or []]
    cache[key] = probs
    return probs


# ---------- gate tables ----------

def c_skills_map(ctx):
    """G4: the skills sweep (check_skills.py): a current skills map, every shot and stage covered, gaps approved."""
    try:
        return [f"skills sweep: {p}" for p in check_skills.check_map(ctx.root)]
    except (OSError, ValueError, KeyError) as e:
        return [f"skills sweep: check_skills failed to run: {e}"]


PAGES = ["modelBookMd", "shotList", "castAndProps", "shotListPage", "productionPage", "spacesPage"]


def c_layout(ctx):
    """check_layout.py, run once per report and shown at every gate."""
    if not hasattr(ctx, "_layout"):
        try:
            found = check_layout.check(ctx.root)
        except (OSError, ValueError, KeyError) as e:
            found = [{"level": "violation", "path": ".", "message": f"check_layout failed to run: {e}"}]
        ctx._layout = [f for f in found if f["level"] == "violation"]
    v = ctx._layout
    if not v:
        return []
    first = "; ".join(f"{f['path']}: {f['message']}" for f in v[:2])
    return [f"layout: {len(v)} violation(s) of the folder standard (run check_layout.py .): {first}"]


def gates_for(ctx):
    sung = ctx.kind == "sung"
    v = ctx.variant
    k = ctx.k
    g = {}
    g["G0"] = ([k("brief"), k("agents"), k("claudeMd"), k("layoutMd"), k("decisions"), k("projectJson")],
               [c_project])
    g["G1"] = (([k("songDoc")] if sung else []) + [k("treatment")], [c_music_yes])
    g["G2"] = ([], [c_song])
    if v == "documentary":
        g["G3"] = ([k("research"), k("sourcesMd")] + ([k("cues")] if sung else []), [c_cues] if sung else [])
        g["G4"] = ([k("shots")], [c_provenance, c_package_decisions, c_skills_map])
        if ctx.pj.get("generatedShots"):   # reconstructions need the catalog and inputs before G5 reads them
            g["G4"] = (g["G4"][0] + [k("catalog"), k("shotInputs")], g["G4"][1] + [c_catalog])
    else:
        g["G3"] = ([k("research"), k("cues"), k("shotList")], [c_cues, c_shot_list])
    if v == "generated":
        g["G4"] = ([k("castAndProps"), k("castReadme"), k("scale"), k("locationsReadme"), k("props"), k("catalog"),
                    k("modelBookMd"), k("shotInputs"), k("shotListPage"), k("productionPage"),
                    k("bookReview"), k("storyboardBook"), k("storyboardPage")],
                   [c_catalog, c_book, c_rows_match, lambda c: c_attach(c),
                    lambda c: c_links(c, [k(x) for x in PAGES if x != "spacesPage" or c.p(k(x)).is_file()]),
                    c_spaces, c_cards, c_storyboard, c_blockouts, c_package_decisions, c_skills_map])
    if v == "code-only":
        g["G4"] = ([k("shotList"), k("castReadme"), k("buildBrief")], [c_package_decisions, c_skills_map])
        g["G5"] = ([], [c_code_pieces_exist])
        g["G6"] = ([k("code") + "/*/review.md"], [])
        g["G7"] = ([], [c_code_pieces_exist, c_code])
    elif v == "generated" or ctx.pj.get("generatedShots"):
        g["G5"] = ([k("sheetReviews") + "/SHEETS*.md"], [c_sheets])
        g["G6"] = ([k("frameReviews") + "/FRAMES*.md"], [c_frames, c_cameras])
        g["G7"] = ([k("shotInputs")], [c_takes, lambda c: c_cameras(c, cards=True)])
    g["G8"] = ([k("editDecisions"), k("roughCuts")], [c_code])
    g["G9"] = ([k("iterations")], [])
    g["G10"] = ([], [c_master])
    g["G11"] = ([k("finalRecord"), k("journal"), k("recipePdf"), k("journalPdf"), k("world"), k("worldMd"), k("worldPage"), k("worldProposedPage"),
                  k("publish")], [])
    g["G12"] = ([k("shortsPlan"), k("shortsFormats")], [])
    g["G13"] = ([k("shortsPlan"), k("posts")], [c_posting])
    return g


def evaluate(root):
    ctx = Ctx(root)
    table = gates_for(ctx)
    results, chain_ok = [], True
    for n in range(14):
        gid = f"G{n}"
        name = (CODE_NAMES.get(gid) if ctx.variant == "code-only" else None) or GATE_NAMES[gid]
        if gid == "G2" and ctx.kind != "sung":
            name = "Sound approved"
        if gid not in table:
            results.append({"gate": gid, "name": name, "status": "not needed", "problems": [], "checkpoint": None})
            continue
        files, checks = table[gid]
        probs = need(ctx, files)
        if not probs:
            for chk in checks:
                try:
                    probs += chk(ctx)
                except (OSError, ValueError, KeyError, TypeError) as e:
                    probs.append(f"check failed to run: {type(e).__name__}: {e}")
        probs += c_layout(ctx)
        cp = CHECKPOINT.get(gid)
        cp_ok = cp is None or ctx.answered(rf"\b{cp}\b")
        if cp and not cp_ok:
            probs.append(f"{cp} is not answered in DECISIONS.md")
        ok = not probs
        status = "pass" if ok and chain_ok else ("files ok, an earlier gate is open" if ok else "open")
        chain_ok = chain_ok and ok
        results.append({"gate": gid, "name": name, "status": status, "problems": probs, "checkpoint": cp,
                        "checkpointAnswered": cp_ok})
    return ctx, results


def counts(ctx):
    out = {}
    s = ctx.pj.get("song") or {}
    out["master seconds"] = s.get("seconds")
    try:
        if placeholder(ctx.p(ctx.k("shotInputs"))):
            raise ValueError("template")
        out["shots"] = len(shot_rows(ctx))
    except (OSError, ValueError):
        try:
            out["shots"] = len(check_shot_list.read_shots(ctx.p(ctx.k("shotList")).read_text(encoding="utf-8"))[1])
        except (OSError, check_shot_list.ParseError):
            out["shots"] = None
    try:
        if placeholder(ctx.p(ctx.k("catalog"))):
            return out
        cat = ctx.json(ctx.k("catalog"))
        out["active cast sheets"] = len(active(ctx, "cast"))
        out["active props"] = len(active(ctx, "props"))
        out["active sets"] = len(active(ctx, "sets"))
        out["set wall views"] = sum(len(i.get("walls") or {}) for i in active(ctx, "sets"))
        out["graphics layers"] = len(cat.get("graphics") or [])
    except (OSError, ValueError):
        pass
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="project root (default: .)")
    ap.add_argument("--require", metavar="GATE", help="exit 1 unless this gate and every earlier one pass")
    ap.add_argument("--record", action="store_true", help="record today's date for passed gates in project.json")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--before-frames", nargs="+", metavar="ID",
                    help="gate before a first-frame batch: G0 to G5 and the camera gate for these shots")
    ap.add_argument("--max-problems", type=int, default=12, help="problems shown per gate (default: 12)")
    a = ap.parse_args()
    if a.require and not re.fullmatch(r"G(?:[0-9]|1[0-3])", a.require):
        ap.error("--require takes G0 to G13")
    root = Path(a.project)
    if not (root / "project.json").is_file():
        print(f"error: {root / 'project.json'} not found (is this a project root? see init_project.py)", file=sys.stderr)
        return 2
    try:
        ctx, results = evaluate(root)
    except ValueError as e:
        msg = f"project.json: {e}" if isinstance(e, json.JSONDecodeError) else str(e)
        if a.json:   # a --json caller always gets JSON
            print(json.dumps({"error": msg}))
        print(f"error: {msg}", file=sys.stderr)
        return 2
    nxt = next((r for r in results if r["status"] not in ("pass", "not needed")), None)
    if a.json:
        doc = {"variant": ctx.variant, "gates": results, "next": nxt and nxt["gate"], "counts": counts(ctx)}
        if a.before_frames:
            early = [r["gate"] for r in results[:6] if r["status"] not in ("pass", "not needed")]
            doc["beforeFrames"] = {"shots": a.before_frames, "openGates": early,
                                   "cameraProblems": c_cameras(ctx, a.before_frames, cards=True)}
        print(json.dumps(doc, indent=2, ensure_ascii=False))
    else:
        print(f"{ctx.pj.get('title', '?')} · variant {ctx.variant} · kind {ctx.kind}\n")
        if nxt:
            print(f"Next gate: {nxt['gate']} {nxt['name']}.")
            if nxt["checkpoint"] and not nxt["checkpointAnswered"]:
                print(f"The director owes {OWES[nxt['checkpoint']]}.")
            elif nxt["checkpoint"]:
                print(f"The director's {nxt['checkpoint']} answer is recorded; see outstanding checks below.")
            else:
                print("No director checkpoint at this gate.")
        else:
            print("Every gate passes.")
        for r in results:
            print(f"{r['gate']:<4}{r['name']:<42}{r['status']}")
            if r["status"] not in ("pass", "not needed") and r is nxt:
                for p in r["problems"][:a.max_problems]:
                    print(f"      - {p}")
                if len(r["problems"]) > a.max_problems:
                    print(f"      - ... {len(r['problems']) - a.max_problems} more (--max-problems)")
        print()
        c = counts(ctx)
        print("\nDepth, this project beside film 7 (a reference, not a quota):")
        for k, ref in FILM7:
            v = c.get(k)
            print(f"  {k:<20}{('-' if v is None else str(v)):>10}   film 7: {ref}")
    if a.record:
        today = datetime.date.today().isoformat()
        gates = ctx.pj.setdefault("gates", {})
        changed = False
        for r in results:
            if r["status"] == "pass" and not (gates.get(r["gate"]) or {}).get("passed"):
                gates.setdefault(r["gate"], {})["passed"] = today
                changed = True
        if changed:
            f = root / "project.json"
            tmp = f.with_name(".project.json.part")
            tmp.write_text(json.dumps(ctx.pj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            os.replace(tmp, f)
            print(f"recorded pass dates in project.json ({today})", file=sys.stderr)
    if a.before_frames:
        early = [r for r in results[:6] if r["status"] not in ("pass", "not needed")]
        cams = c_cameras(ctx, a.before_frames, cards=True)
        sys.stdout.flush()
        print(f"\nBefore frames ({' '.join(a.before_frames)}): "
              f"{'G0 to G5 pass' if not early else 'open: ' + ', '.join(r['gate'] for r in early)}; "
              f"camera gate {'passes' if not cams else 'blocks ' + str(len(cams))}", file=sys.stderr)
        for p in cams[:a.max_problems]:
            print(f"  - {p}", file=sys.stderr)
        if early or cams:
            print("Do not make these first frames yet: refusing.", file=sys.stderr)
            return 1
    if a.require:
        n = int(a.require[1:])
        ok = all(r["status"] in ("pass", "not needed") for r in results[:n + 1])
        if not ok:
            print(f"\n{a.require} has not passed: refusing.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
