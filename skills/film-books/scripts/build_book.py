#!/usr/bin/env python3
"""build_book: one data file plus one page template gives one HTML page a director can decide from.

  python3 build_book.py DATA.json [--template book.html] [--out pages/NAME.html] [--takes DIR] [--text LIST.md]

The data file is the source; the page is generated; nobody edits the page. Run it again whenever a still or a take
arrives: a card's status comes from the files on disk, not from a field somebody has to remember to change.

What it does
  1. Reads DATA.json (shape: templates/card.schema.json; a worked example: templates/example-book.json).
  2. Checks it: ids present and unique, ranges in order, and private details in any text (home-folder paths, email
     addresses, any --forbid word): reported as notes, and as errors with --public.
  3. Looks on disk for every file the data names (stills, last frames, reference sheets, takes, audio, the film) and
     gives each shot a state:
        still      a still, last frame or upload it names is not on disk yet
        ready      everything it needs is on disk; the take can be run
        take       its take is on disk (video.saveAs or take, looked for in --takes)
        elsewhere  it is being made by another route (an alternative marked "route": true, or a hand-set "status")
        edit       nothing to generate: an edit-only card
  4. Writes the page: the template with the title and the checked data put in. All links are relative to the page,
     images stay files (never base64 inside the page), and the page loads nothing from the network.
  5. With --text, writes the same list as Markdown (every prompt, upload, alternative, check and reference card),
     for agents and for searching.
Every output is written beside its final name and renamed into place, so a page open in a browser is never half
written and no other name of an existing file is touched.

Paths inside DATA.json are relative to the folder of DATA.json (or to --root; pass --root . from the film root to
write them as film paths such as 07-sheets/out/cast/C01.png). The page is written to pages/<data name>.html beside
DATA.json unless --out says otherwise: in the film folder standard (film-project, references/layout.md) a data
file sits in its stage folder and its page in that stage's pages/ folder.

Templates (in ../templates): book.html (cards with prompts, copy buttons, filters, done ticks, a budget bar),
board.html (one picture card per shot with a note box, for approving a board), review.html (the film with a jump per
shot and a note box per shot). Any HTML file holding the two markers <!--BOOK:TITLE--> and <!--BOOK:DATA--> works.

Examples (from the film root; $FB is this skill's folder)
  build_book.py 09-takes/book-r2.json --root . --takes 09-takes/flow/out --text 09-takes/book-r2.md
                                           # writes 09-takes/pages/book-r2.html
  build_book.py 06-production/board-book.json --root . --template $FB/templates/board.html --out 06-production/pages/board.html
  build_book.py 12-notes/notes-v4.json --root . --template $FB/templates/review.html --out 12-notes/pages/notes-v4.html
  build_book.py 06-production/board-book.json --root . --template $FB/templates/board.html \
                --out 06-production/pages/share/board.html --public --forbid "the subject's surname"
  build_book.py book.json --check          # validate and print the states; write nothing

Standard library only. ffmpeg and ffprobe are needed only when a shot names a "plate" video to take a "now" frame from;
that frame is written to now/<id>.jpg in the stage's out/ folder when the page is in a pages/ folder (beside the page
otherwise), because a frame is media and pages/ holds only generated pages.
See the regeneration book in references/book-patterns.md.
Exit code: 0; 1 when the data has errors (or, with --public, private details); 2 on a usage error.
"""
import argparse, html, json, os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True   # importing pagekit must not leave __pycache__ in the skill folder
from pathlib import Path

import pagekit as K
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
STATES = {"still": "still to make", "ready": "ready to run", "take": "take in", "elsewhere": "made elsewhere", "edit": "edit only"}
IMAGE, AUDIO = (".png", ".jpg", ".jpeg", ".webp"), (".wav", ".mp3", ".m4a", ".flac", ".ogg")
REF_GROUPS = ("sheets", "looks", "places", "props")
PRIVATE = [(re.compile(r"(?:/home|/Users)/[^/\s\"']+"), "an absolute path under a home folder"),
           (re.compile(r"[A-Za-z]:\\Users\\"), "an absolute path under a home folder"),
           (re.compile(r"\b[\w.+-]+@[\w-]+\.[A-Za-z]{2,}\b"), "an email address"),
           (re.compile(r"\bdata:image/[a-z+]+;base64,", re.I), "an image as a base64 payload (keep images as files)")]



# A storyboard the director can read (director, 12 Dec 2026: "I want to have a correct storyboard, a good one where
# I understand what's happening"). Every panel is a drawn picture of the shot: a pencil sketch, or the kept still or
# render once it exists. Stick figures, grey boxes and placeholder sketches are refused; the look still decides.
PANEL_KINDS = ("sketch", "still", "render")
PLACEHOLDER_NAME = re.compile(r"placeholder|stick|grey|gray|blockout|guide|dummy|todo|\btmp\b|temp", re.I)


def panel_problems(shot, path_of):
    """Why a storyboard shot's panel is not a proper drawn panel ([] when it is). path_of(rel) -> Path."""
    sid, pn = shot.get("id"), shot.get("panel")
    if not isinstance(pn, dict) or not pn.get("file"):
        return [f"shot {sid}: no drawn panel (panel: {{file, kind}}; a sketch, or the kept still or render)"]
    out = []
    if pn.get("kind") not in PANEL_KINDS:
        out.append(f"shot {sid}: panel kind {pn.get('kind')!r} is not one of {', '.join(PANEL_KINDS)}")
    if PLACEHOLDER_NAME.search(Path(str(pn["file"])).name):
        out.append(f"shot {sid}: panel {pn['file']} is named like a placeholder or a blockout guide")
    for k, what in (("framing", "the camera"), ("place", "the place")):
        if not (shot.get(k) or pn.get(k)):
            out.append(f"shot {sid}: the panel needs {what} under it ({k})")
    f = path_of(pn["file"])
    if not f.is_file():
        return out + [f"shot {sid}: panel {pn['file']} is not on disk"]
    if not shutil.which("ffmpeg"):
        return out   # the pixel guard needs ffmpeg; the names and fields are still checked
    W, H = 384, 216
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    px = r.stdout
    if r.returncode or len(px) != W * H:
        return out + [f"shot {sid}: panel {pn['file']} does not open as a picture"]
    counts = [0] * 256
    for v in px:
        counts[v] += 1
    bg = counts.index(max(counts))
    ink = [abs(v - bg) > 40 for v in px]
    cells = {(i % W * 12 // W, i // W * 9 // H) for i, x in enumerate(ink) if x}   # a 12 x 9 grid over the frame
    tones = [sum(counts[k * 16:k * 16 + 16]) for k in range(16)]
    major = [n for n in tones if n >= len(px) * 0.01]
    # Measured on 12 Dec 2026: a line sketch drew in 64 of 108 cells, a stick figure in 6; grey boxes were 3 flat
    # tones covering 18% of the frame, a line sketch 4 tones and 3% ink.
    if len(cells) < 25:
        out.append(f"shot {sid}: panel {pn['file']} is drawn in only {len(cells)} of 108 parts of the frame: "
                   "a stick figure or an empty frame? Draw the place, the people and the action")
    elif len(major) <= 3 and sum(ink) / len(px) >= 0.10:
        out.append(f"shot {sid}: panel {pn['file']} is {len(major)} flat tones: grey boxes, not a drawn panel?")
    return out


class Book:
    def __init__(self, data, root, out_dir, takes, fps):
        self.data, self.root, self.out_dir, self.takes = data, root, out_dir, takes
        self.fps = fps or data.get("fps")
        self.errors, self.warnings, self.outside = [], [], 0
        self.storyboard = False   # set for templates/board.html: every shot needs a proper drawn panel
        self.still_jobs = []
        self.job_ids = set()

    # ---- files
    def path(self, rel):
        return (self.root / rel).resolve() if rel else None

    def file(self, rel, caption=None):
        """a file the data names: where the page links to, and whether it is on disk now"""
        if not rel:
            return None
        if re.match(r"^[a-z][a-z0-9+.-]*:", str(rel), re.I):
            self.errors.append(f"{rel[:60]}: a URL or payload where a file path belongs")
            return None
        p = self.path(rel)
        href = os.path.relpath(p, self.out_dir).replace(os.sep, "/")
        if href.startswith("../"):
            self.outside += 1
        out = {"name": p.name, "href": quote(href), "exists": p.is_file()}
        if caption:
            out["caption"] = caption
        return out

    def tc(self, frame):
        s, f = divmod(int(frame), int(round(self.fps)))
        return f"{s // 60:02d}:{s % 60:02d}:{f:02d}"

    # ---- one part of a shot
    def prompt_block(self, label, part):
        if not part or not part.get("prompt"):
            return None
        return {"label": label, "prompt": part["prompt"], "attach": list(part.get("images", [])),
                "attachMissing": [i for i in part.get("images", []) if not self.path(i).is_file()],
                "check": part.get("check", "")}

    def now_frame(self, shot):
        """the shot as it is cut now: a given picture, or the middle frame of its plate, extracted once"""
        if shot.get("now"):
            return self.file(shot["now"], "Now in the cut")
        plate = self.path(shot.get("plate"))
        if not plate:
            return None
        # A frame is media: in the film folder standard it goes in the stage's ignored out/ folder, never in pages/.
        media = self.out_dir.parent / "out" if self.out_dir.name == "pages" else self.out_dir
        out = media / "now" / f"{safe(shot['id'])}.jpg"
        if not out.exists() and plate.is_file() and shutil.which("ffmpeg") and shutil.which("ffprobe") and not self.dry:
            out.parent.mkdir(parents=True, exist_ok=True)
            dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(plate)],
                                 capture_output=True, text=True).stdout.strip()
            tmp = out.with_name(out.stem + ".part.jpg")
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{float(dur or 0) / 2:.3f}", "-i", str(plate), "-frames:v", "1",
                                "-vf", "scale=640:-2", "-q:v", "3", str(tmp)])
            if r.returncode == 0 and tmp.exists():
                tmp.replace(out)
            else:
                self.warnings.append(f"shot {shot['id']}: no frame could be read from {shot['plate']}")
        href = os.path.relpath(out, self.out_dir).replace(os.sep, "/")
        if href.startswith("../"):
            self.outside += 1
        return {"name": out.name, "href": quote(href), "exists": out.is_file(), "caption": "Now in the cut"}

    def take_file(self, shot, video):
        name = shot.get("take") or (video or {}).get("saveAs")
        if not name:
            return None
        base = self.takes if self.takes else self.root
        p = (base / name).resolve()
        return {"name": name, "href": quote(os.path.relpath(p, self.out_dir).replace(os.sep, "/")), "exists": p.is_file()}

    def state(self, shot, still, last, take, video, alts):
        override = shot.get("status")
        if override:
            st = override if isinstance(override, str) else override.get("state", "elsewhere")
            label = STATES.get(st, st) if isinstance(override, str) else override.get("label", STATES.get(st, st))
            if st not in STATES:
                self.errors.append(f"shot {shot['id']}: status \"{st}\" is not one of {', '.join(STATES)}")
            if st == "take" and not (take and take["exists"]):
                self.warnings.append(f"shot {shot['id']}: take status ignored, output is absent")
            elif st == "ready" and take and take["exists"]:
                return "take", STATES["take"]
            else:
                return st, label
        if still and not still["exists"]:
            return "still", "still to make"
        if last and not last["exists"]:
            return "still", "last frame to make"
        routed = next((a for a in alts if a.get("route")), None)
        if routed:
            return "elsewhere", routed["name"]
        if take and take["exists"]:
            return "take", "take in"
        if video:
            return "ready", "ready to run"
        return "edit", "edit only"

    def image_job(self, cid, title, part):
        """An image can be ready to make before the video that depends on it."""
        if not part.get("prompt") or not part.get("file") or part.get("wait") or part.get("stale"):
            return
        refs = []
        for name in part.get("images", []):
            ref = self.file(name)
            if not ref or not ref["exists"]:
                return
            refs.append({"src": ref["href"], "label": name, "copy": name})
        self.job_ids.add(cid)
        self.still_jobs.append(K.card(cid, title, settings="Google Flow · image", refs=refs,
                                      prompt=part["prompt"], save_as=part["file"], tick=False,
                                      notes=[part["check"]] if part.get("check") else part.get("checks")))

    def shot(self, shot, n):
        sid = shot.get("id")
        if sid in (None, ""):
            self.errors.append(f"shots[{n}]: no id")
            sid = shot["id"] = f"?{n}"
        sid = str(sid)
        out = {"id": sid, "title": shot.get("title", ""), "round": int(shot.get("round", 1)), "sung": bool(shot.get("sung"))}
        if not out["title"]:
            self.warnings.append(f"shot {sid}: no title")
        rng = shot.get("film") or ([shot["startFrame"], shot["endFrame"]] if "startFrame" in shot and "endFrame" in shot else None)
        if rng:
            a, b = int(rng[0]), int(rng[1])
            if b <= a:
                self.errors.append(f"shot {sid}: range {a}-{b} is empty or backwards (out points are exclusive)")
            out["range"] = [a, b]
            if self.fps:
                out["tc"] = f"{self.tc(a)}–{self.tc(b)}"
                out["seconds"] = round((b - a) / self.fps, 2)
        for k_out, keys in (("action", ("action",)), ("line", ("line", "lyric")), ("why", ("why",)), ("edit", ("edit",)),
                            ("note", ("note",)), ("provenance", ("provenance",)), ("label", ("label",)),
                            ("framing", ("framing",)), ("moves", ("moves",)), ("graphic", ("graphic", "graphics")),
                            ("place", ("place",))):
            v = next((shot[k] for k in keys if shot.get(k)), None)
            if not v and isinstance(shot.get("panel"), dict):
                v = shot["panel"].get(k_out)   # camera and place may sit on the panel
            if v:
                out[k_out] = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
        if shot.get("faceCheck"):
            out["faceCheck"] = True
        out["checks"] = [str(c) for c in shot.get("checks", [])]
        video = shot.get("video") or shot.get("veo")
        still_part, last_part = shot.get("still") or {}, shot.get("lastFrame") or {}
        still = self.file(still_part.get("file"), "First frame")
        last = self.file(last_part.get("file"), "Last frame")
        figs = [f for f in (self.now_frame(shot), still, last) if f]
        if shot.get("frame"):
            figs.insert(0, self.file(shot["frame"], "Picked frame"))
        pn = shot.get("panel") if isinstance(shot.get("panel"), dict) else {}
        if pn.get("file"):
            figs.insert(0, self.file(pn["file"], f"Panel: {pn.get('kind', '?')}"))
        if self.storyboard:
            self.errors += panel_problems(shot, self.path)
        out["figures"] = [f for f in figs if f]
        alts = []
        for name, alt in [(a.get("name", "Alternative"), a) for a in shot.get("alternatives", [])] + \
                         ([("Seedance", shot["seedance"])] if shot.get("seedance") else []):
            if K.failed(alt):
                continue
            rows = [[k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)] for k, v in alt.items()
                    if k not in ("prompt", "name", "route", "note")]
            alts.append({"name": name, "note": alt.get("note", ""), "rows": rows, "prompt": alt.get("prompt", ""), "route": bool(alt.get("route"))})
        out["alternatives"] = alts
        take = self.take_file(shot, video)
        if take:
            out["take"] = take
        if video:
            settings = [video.get("tool"), video.get("mode"), video.get("model"), video.get("aspect"),
                        f'{video["seconds"]} s' if video.get("seconds") else None, video.get("resolution"),
                        ("sound " + str(video["sound"])) if video.get("sound") else None]
            out["video"] = {"settings": " · ".join(str(x) for x in settings if x), "prompt": video.get("prompt", ""),
                            "saveAs": video.get("saveAs", ""), "useFrom": video.get("useFrom", ""),
                            "first": self.file(video.get("first")), "last": self.file(video.get("last")),
                            "seconds": video.get("seconds"), "check": video.get("check", "")}
            if not video.get("prompt"):
                self.warnings.append(f"shot {sid}: a video block without a prompt")
            for key in ("first", "last"):
                f = out["video"][key]
                if f and not f["exists"] and not (still and not still["exists"]) and not (last and not last["exists"]):
                    self.warnings.append(f"shot {sid}: video.{key} {video[key]} is not on disk")
        out["prompts"] = [b for b in (self.prompt_block("Still prompt", still_part), self.prompt_block("Last-frame prompt", last_part)) if b]
        if shot.get("audio"):
            out["audio"] = self.file(shot["audio"])
        out["uploads"] = []
        for u in shot.get("uploads", []):
            f = self.file(u.get("file"), u.get("label", ""))
            if f:
                f["kind"] = "audio" if f["name"].lower().endswith(AUDIO) else "image" if f["name"].lower().endswith(IMAGE) else "file"
                f["note"] = u.get("note", "")
                out["uploads"].append(f)
        out["state"], out["stateLabel"] = self.state(shot, still, last, take, video, alts)
        required = out["uploads"] + [still, last, out.get("audio")]
        if video:
            required.extend(out["video"].get(k) for k in ("first", "last"))
        missing = [f["name"] for f in required if f and not f["exists"]]
        if out["state"] in ("ready", "elsewhere") and missing:
            out["state"], out["stateLabel"] = "still", "missing " + ", ".join(missing)
        if out["state"] == "ready" and not (video and video.get("prompt") and video.get("saveAs")):
            out["state"], out["stateLabel"] = "still", "video prompt or save name"
        if out["state"] in ("ready", "elsewhere") and (shot.get("wait") or shot.get("stale")):
            out["state"], out["stateLabel"] = "still", "updated inputs or prompt"
        if out["state"] == "still" and not (shot.get("wait") or shot.get("stale")):
            if still and not still["exists"]:
                self.image_job(f"{sid}-first", "First frame", still_part)
            elif last and not last["exists"]:
                self.image_job(f"{sid}-last", "Last frame", last_part)
        out["tick"] = out["state"] in ("ready", "elsewhere") and bool(video or alts)
        cost = shot.get("cost", (video or {}).get("seconds"))
        if isinstance(cost, (int, float)):
            out["cost"] = cost
        return out

    def reference(self, group, item, n):
        f = self.file(item.get("file"))
        if f and not f["exists"]:
            self.image_job(f"{group}-{item.get('id', n)}", item.get("name") or item.get("title", ""), item)
        return {"group": group, "id": str(item.get("id", n)), "name": item.get("name") or item.get("title") or str(item.get("id", n)),
                "state": "take" if f and f["exists"] else "still", "stateLabel": "made" if f and f["exists"] else "to make",
                "use": item.get("use", ""), "figure": f, "attach": list(item.get("images", [])), "prompt": item.get("prompt", ""),
                "text": item.get("text", ""), "checks": [str(c) for c in item.get("checks", [])]}

    def build(self, dry=False, storage_key=None, stamp=True):
        self.dry = dry
        d = self.data
        if not isinstance(d.get("shots"), list):
            self.errors.append('no "shots" list')
        shots = [self.shot(s, n) for n, s in enumerate(d.get("shots") or [])
                 if not any(K.failed(x) for x in (s, s.get("video"), s.get("veo"), s.get("still"), s.get("lastFrame")))]
        seen = {}
        for s in shots:
            key = (s["id"])
            if key in seen:
                self.errors.append(f"shot id {s['id']} appears twice")
            seen[key] = 1
        prev = None
        for s in shots:
            if "range" in s:
                if prev and s["range"][0] < prev["range"][1]:
                    self.warnings.append(f"shot {s['id']} starts at {s['range'][0]}, before shot {prev['id']} ends ({prev['range'][1]})")
                prev = s
        refs = []
        for g in REF_GROUPS:
            refs += [self.reference(g, item, n) for n, item in enumerate(d.get(g) or []) if not K.failed(item)]
        refs += [self.reference(item.get("group", "references"), item, n) for n, item in enumerate(d.get("references") or []) if not K.failed(item)]
        counts = {}
        for s in shots:
            counts[s["state"]] = counts.get(s["state"], 0) + 1
        title = d.get("title") or "Shot book"
        film = None
        if d.get("film") and not K.failed(d["film"]):
            fd = d["film"] if isinstance(d["film"], dict) else {"file": d["film"]}
            film = self.file(fd.get("file"))
            if film and not film["exists"]:
                self.errors.append("the named film is missing")
            if film and fd.get("captions"):
                film["captions"] = self.file(fd["captions"])
                if film["captions"] and not film["captions"]["exists"]:
                    self.errors.append("the named caption file is missing")
        budget = d.get("budget")
        if budget and not isinstance(budget.get("total"), (int, float)):
            self.errors.append("budget.total must be a number")
        for text, where in walk_strings(d):
            for rx, what in PRIVATE:
                if rx.search(text):
                    self.private.append(f"{where}: {what}")
        book = {"title": title, "label": d.get("label", ""), "lead": d.get("lead", ""), "fps": self.fps,
                "howto": list(d.get("howto", [])), "summary": d.get("summary", ""), "question": d.get("question", ""),
                "budget": budget, "takesDir": d.get("takesDir", ""), "film": film,
                "storageKey": storage_key or "book-" + (safe(title).lower() or "page"),
                "latestRound": max([s["round"] for s in shots] or [1]), "rounds": sorted({s["round"] for s in shots}),
                "counts": counts, "stateNames": STATES, "shots": shots, "references": refs}
        if stamp:
            book["built"] = K.stamp()
        return book

    private = None


def safe(text):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", str(text)).strip("-")


def walk_strings(o, where="data"):
    if isinstance(o, str):
        yield o, where
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from walk_strings(v, f"{where}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_strings(v, f"{where}[{i}]")


def write(path, text):
    """beside the final name, then renamed into place"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def markdown(book):
    md = [f"# {book['title']}", "", book["lead"], ""] if book["lead"] else [f"# {book['title']}", ""]
    for s in book["shots"]:
        md += [f"## {s['id']} · {s['title']}", ""]
        bits = []
        if "range" in s:
            bits.append(f"frames {s['range'][0]}–{s['range'][1]}" + (f" ({s['tc']}, {s['seconds']} s)" if "tc" in s else ""))
        if s.get("action"):
            bits.append(s["action"])
        bits.append(f"round {s['round']}")
        bits.append(f"status: {s['stateLabel']}")
        md.append("- " + " · ".join(bits))
        for key, name in (("line", "Line"), ("why", "Why"), ("provenance", "Provenance"), ("label", "Label"), ("edit", "Edit")):
            if s.get(key):
                md.append(f"- **{name}** {s[key]}")
        for f in s["figures"]:
            md.append(f"- **{f.get('caption', 'Picture')}** `{f['name']}`" + ("" if f["exists"] else " (not made yet)"))
        v = s.get("video")
        if v:
            md += [f"- **Run** {v['settings']}" + (f", ingested as `{v['saveAs']}` (keep the supplier's file name when saving)" if v["saveAs"] else ""), "", "```text", v["prompt"], "```"]
        for u in s["uploads"]:
            md.append(f"- **Upload** {u.get('caption') or u['name']}: `{u['name']}`" + ("" if u["exists"] else " (not made yet)")
                      + (f" · {u['note']}" if u.get("note") else ""))
        for p in s["prompts"]:
            md += [f"- **{p['label']}**" + (", attach in this order: " + ", ".join(f"`{i}`" for i in p["attach"]) if p["attach"] else ""),
                   "", "```text", p["prompt"], "```"]
        for alt in s["alternatives"]:
            md.append(f"- **Alternative: {alt['name']}**" + (" (the route this shot is taking)" if alt["route"] else "")
                      + (f" · {alt['note']}" if alt["note"] else ""))
            if alt["prompt"]:
                md += ["", "```text", alt["prompt"], "```"]
        for c in s["checks"]:
            md.append(f"- [ ] {c}")
        md.append("")
    for r in book["references"]:
        md += [f"## Reference ({r['group']}) {r['id']} · {r['name']}", "", f"- status: {r['stateLabel']}"
               + (f" · `{r['figure']['name']}`" if r["figure"] else "")]
        if r["use"]:
            md.append(f"- **Use** {r['use']}")
        if r["text"]:
            md.append(f"- **Fixed text** {r['text']}")
        if r["attach"]:
            md.append("- **Attach, in this order** " + ", ".join(f"`{i}`" for i in r["attach"]))
        if r["prompt"]:
            md += ["", "```text", r["prompt"], "```"]
        md.append("")
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="the data file (JSON)")
    ap.add_argument("--template", help="page template (default: ../templates/book.html beside this script)")
    ap.add_argument("--out", help="the page to write (default: pages/<data name>.html beside the data file)")
    ap.add_argument("--root", help="folder the data file's paths are relative to (default: the data file's folder)")
    ap.add_argument("--takes", help="folder where takes are saved (default: \"takesDir\" in the data file, else the root)")
    ap.add_argument("--text", help="also write the list as Markdown to this file")
    ap.add_argument("--fps", type=float, help="frames per second for timecodes (default: \"fps\" in the data file)")
    ap.add_argument("--storage-key", help="name under which the page keeps done ticks and notes in the browser "
                                          "(default: from the title; keep it the same between builds or ticks are lost)")
    ap.add_argument("--public", action="store_true", help="the page will leave this machine: treat private details "
                                                          "(home paths, email addresses) as errors; the build time is printed and kept in <meta name=\"built\">")
    ap.add_argument("--forbid", action="append", default=[], metavar="WORD",
                    help="a word that must not appear anywhere in the data (a personal name, a workspace id, a machine "
                         "name); may be given several times; matched without regard to case")
    ap.add_argument("--check", action="store_true", help="validate and print the states; write nothing")
    a = ap.parse_args()

    data_path = Path(a.data).resolve()
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"build_book: cannot read {a.data}: {e}")
    if not isinstance(data, dict):
        sys.exit("build_book: the data file must be a JSON object with a \"shots\" list")
    root = Path(a.root).resolve() if a.root else data_path.parent
    out = Path(a.out).resolve() if a.out else data_path.parent / "pages" / (data_path.stem + ".html")
    takes = Path(a.takes).resolve() if a.takes else ((root / data["takesDir"]).resolve() if data.get("takesDir") else None)
    template = Path(a.template) if a.template else HERE.parent / "templates" / "book.html"
    try:
        page = template.read_text(encoding="utf-8")
    except OSError as e:
        sys.exit(f"build_book: cannot read the template {template}: {e}")
    for marker in ("<!--BOOK:TITLE-->", "<!--BOOK:DATA-->"):
        if marker not in page:
            sys.exit(f"build_book: {template} has no {marker} marker")

    b = Book(data, root, out.parent, takes, a.fps)
    b.storyboard = template.name == "board.html"
    b.private = []
    for word in a.forbid:
        PRIVATE.append((re.compile(re.escape(word), re.I), f"the forbidden word \"{word}\""))
    book = b.build(dry=a.check, storage_key=a.storage_key, stamp=True)   # public copies print it too (13 Dec 2026)
    if K._PIC_BY_NUMBER.search(book["question"]):
        b.errors.append("put choices beside the pictures with pagekit.choice or pagekit.pick")
    if a.public:
        b.errors += b.private
    else:
        b.warnings += b.private
    if b.outside:
        b.warnings.append(f"{b.outside} links leave the page's folder (../): serve a common parent folder and open the page "
                          "by its path under it, or the pictures will not load")
    for w in b.warnings:
        print("note:", w, file=sys.stderr)
    for e in b.errors:
        print("ERROR:", e, file=sys.stderr)
    summary = f"{len(book['shots'])} shots: " + (", ".join(f"{v} {STATES.get(k, k)}" for k, v in sorted(book["counts"].items())) or "none")
    refs_missing = sum(1 for r in book["references"] if r["state"] == "still")
    if book["references"]:
        summary += f"; {len(book['references'])} references, {refs_missing} to make"
    if b.errors:
        sys.exit(summary + f"\nbuild_book: {len(b.errors)} errors, nothing written")
    if a.check:
        print(summary + " (checked, nothing written)")
        return
    # Keep the planning list complete for the Markdown twin. Never embed blocked prompts in the page.
    visible = dict(book)
    later = []
    # Only the generation book holds back what cannot run yet; a board or a notes review shows every shot
    # (filtering there dropped every motion shot from board.html).
    split = template.name not in ("board.html", "review.html")
    for group in ("shots", "references"):
        visible[group] = []
        for item in book[group]:
            if split and item["state"] == "still":
                if not (group == "references" and f"{item.get('group')}-{item['id']}" in b.job_ids):   # already under "ready to make"
                    later.append(item)
            else:
                visible[group].append(item)
    visible["counts"] = {k: n for k, n in book["counts"].items() if k != "still"}
    visible["rounds"] = sorted({s["round"] for s in visible["shots"]})
    visible["latestRound"] = max(visible["rounds"], default=1)
    payload = json.dumps(visible, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "\\u003c!--")
    page = page.replace("<!--BOOK:TITLE-->", html.escape(book["title"]))
    styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", page, re.S | re.I))
    body = re.search(r"<body[^>]*>(.*)</body>", page, re.S | re.I)
    inner = body.group(1) if body else re.sub(r"<style[^>]*>.*?</style>", "", page, flags=re.S | re.I)
    if "<!--BOOK:IMAGES-->" in inner:
        images = K.section("Images ready to make", "".join(b.still_jobs)) if b.still_jobs else ""
        inner = inner.replace("<!--BOOK:IMAGES-->", images)
    inner = inner.replace("<!--BOOK:DATA-->", payload, 1)
    inner += K.later(later, lambda item: [item["stateLabel"]], title=lambda item: "")
    write(out, K.page(book["title"], inner, store=book["storageKey"], styles=styles, generated_by="build_book.py",
                      public=a.public, built=book.get("built")))   # one stamp: the top line and the footer agree
    if a.text:
        write(Path(a.text).resolve(), markdown(book))
    print(summary + f" -> {a.out or out}")


if __name__ == "__main__":
    main()
