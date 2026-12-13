#!/usr/bin/env python3
"""blockout_data: the shared library of the film-blockout Python scripts (build_page.py, check_cameras.py,
codex_lines.py, split_scene.py). Not a command: run those instead.

A film keeps one folder per location under 06-production/blockouts/ (the folder standard numbered-v1):

    06-production/blockouts/L01/L01.json      geometry: rooms, openings, objects, setups, assumptions
    06-production/blockouts/L01/cameras.json  shots: camera, people, prop overrides, brief, notes, decision, review
    06-production/blockouts/out/L01/          [git-ignored] plan.png, <ID>-guide.png, <ID>-card.png, layout.json, SHOTS.md

Paths come from the film's project.json "paths" map, else the standard's defaults below
(film-project/templates/layout.json). A one-file scene folder (film 7's form: shots inside each scene file) is read with
scenes_dir= instead.

shot_hash() matches render.mjs exactly: sha256 over canonical JSON (sorted keys, no spaces, numbers written as
JavaScript writes them) of the geometry without "shots" and the shot without "review" and "history", first 16 hex.
Standard library only.
"""
import hashlib
import json
import os
import re
from decimal import Decimal
from pathlib import Path

# film-project templates/layout.json "paths" (numbered-v1); project.json "paths" overrides any of them
DEFAULTS = {
    "blockouts": "06-production/blockouts",
    "shots": "06-production/shots.json",
    "shotInputs": "06-production/shot-inputs.json",
    "catalog": "06-production/catalog.json",
    "productionPages": "06-production/pages",
    "productionReviews": "06-production/reviews",
    "frames": "08-frames",
    "firstFramePattern": "08-frames/out/current/{id}-start.png",
    "sheetPattern": "07-sheets/out/{group}/{id}.png",
    "wallPattern": "07-sheets/out/walls/{id}-{d}.webp",
    "blockoutPromptPattern": "08-frames/prompts/{id}-blockout.md",
    "decisions": "DECISIONS.md",
}
GUIDE_SENTENCE = ("The second image is the camera and layout guide: copy its camera position, lens, horizon, wall "
                  "positions, furniture and the place and facing of every figure. Its grey shapes are stand-ins; "
                  "take people, materials and light from the other images.")


def find_project(start="."):
    d = Path(start).resolve()
    for p in [d, *d.parents]:
        if (p / "project.json").is_file():
            return p
    return None


class Project:
    """Project(root).p("blockouts") -> absolute path from project.json paths or the defaults."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.json = {}
        f = self.root / "project.json"
        if f.is_file():
            try:
                self.json = json.loads(f.read_text(encoding="utf-8"))
            except ValueError:
                self.json = {}
        self.paths = dict(DEFAULTS)
        self.paths.update(self.json.get("paths") or {})

    def rel(self, key, **fmt):
        v = self.paths[key]
        return v.format(**fmt) if fmt else v

    def p(self, key, **fmt):
        return self.root / self.rel(key, **fmt)

    def relpath(self, path):
        path = Path(path).resolve()
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def config(self):
        """Per-film settings for the page and the prompts: project.json "blockout" over the defaults."""
        title = self.json.get("title") or self.root.name
        c = {"title": f"{title} location review", "storageKey": f"{self.json.get('slug') or self.root.name}-blockout-review-v1",
             "exportPrefix": f"{self.json.get('slug') or self.root.name}-blockout-review", "priorLabel": "first frames"}
        c.update(self.json.get("blockout") or {})
        return c


# ---------------------------------------------------------------- canonical JSON and hashes
def js_number(x):
    """A number written as JavaScript's JSON.stringify writes it."""
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        return "null"
    if x == 0:
        return "0"
    d = Decimal(repr(x)).normalize()
    sign, digits, exp = d.as_tuple()
    s = "".join(map(str, digits))
    k, n = len(s), len(s) + exp  # value = 0.s * 10^n
    if k <= n <= 21:
        out = s + "0" * (n - k)
    elif 0 < n <= 21:
        out = s[:n] + "." + s[n:]
    elif -6 < n <= 0:
        out = "0." + "0" * (-n) + s
    else:
        e = n - 1
        out = s[0] + ("." + s[1:] if k > 1 else "") + "e" + ("+" if e >= 0 else "-") + str(abs(e))
    return ("-" if sign else "") + out


def canon(v):
    if isinstance(v, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canon(v[k]) for k in sorted(v)) + "}"
    if isinstance(v, list):
        return "[" + ",".join(canon(x) for x in v) + "]"
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return js_number(v)
    return json.dumps(v, ensure_ascii=False)


def shot_hash(geo, shot):
    g = {k: v for k, v in geo.items() if k != "shots"}
    s = {k: v for k, v in shot.items() if k not in ("review", "history")}
    return hashlib.sha256((canon(g) + "\n" + canon(s)).encode("utf-8")).hexdigest()[:16]


def cam_same(a, b, pos=2e-3, focal=0.5, roll=0.05):
    """The review page's tolerance: 2 mm on pos and target, 0.5 mm focal, 0.05 degree roll, same up when given."""
    if not a or not b:
        return False
    try:
        if any(abs(x - y) > pos for x, y in zip(a["pos"], b["pos"])) or any(
                abs(x - y) > pos for x, y in zip(a["target"], b["target"])):
            return False
        if abs(a["focal"] - b["focal"]) > focal or abs((a.get("roll") or 0) - (b.get("roll") or 0)) > roll:
            return False
        if a.get("up") and b.get("up") and any(abs(x - y) > 1e-3 for x, y in zip(a["up"], b["up"])):
            return False
    except (KeyError, TypeError):
        return False
    return True


def approved(shot, camera_ids):
    """An answer choosing another angle cannot approve this one, even in an old export."""
    review = shot.get("review") or {}
    choice = (review.get("answer") or {}).get("id")
    return (review.get("verdict") == "right" and cam_same(review.get("cameraApproved"), shot.get("camera"))
            and (choice not in camera_ids or choice == shot["id"]))


def open_question(shot):
    review = shot.get("review") or {}
    choice = (review.get("answer") or {}).get("id")
    return bool(shot.get("decision") and (not choice or choice == "other")
                and not (review.get("note") or "").strip())


# ---------------------------------------------------------------- locations
class Location:
    def __init__(self, key, geo_path, cam_path, geo, cams):
        self.key, self.geo_path, self.cam_path, self.geo, self.cams = key, geo_path, cam_path, geo, cams

    @property
    def shots(self):
        return self.cams.get("shots") or []

    def merged(self):
        s = dict(self.geo)
        s["set"] = s.get("set") or s.get("location") or self.key
        s["shots"] = self.shots
        return s

    def sets(self):
        """The catalog set ids this location stands for."""
        out = list(self.geo.get("sets") or [])
        for k in ("set",):
            if self.geo.get(k) and self.geo[k] not in out:
                out.append(self.geo[k])
        return out or [self.key]

    def files(self):
        return [p for p in (self.geo_path, self.cam_path) if p]


def load_locations(blockouts=None, scenes_dir=None):
    """Locations in the split form (blockouts/<L>/<L>.json and cameras.json), or one-file scenes (scenes_dir)."""
    out = []
    if scenes_dir:
        for f in sorted(Path(scenes_dir).glob("*.json")):
            scene = json.loads(f.read_text(encoding="utf-8"))
            geo = {k: v for k, v in scene.items() if k != "shots"}
            out.append(Location(f.stem, f, None, geo, {"shots": scene.get("shots") or []}))
        return out
    b = Path(blockouts)
    if not b.is_dir():
        return out
    for d in sorted(p for p in b.iterdir() if p.is_dir() and p.name != "out"):
        g = d / f"{d.name}.json"
        if not g.is_file():
            continue
        c = d / "cameras.json"
        geo = json.loads(g.read_text(encoding="utf-8"))
        cams = json.loads(c.read_text(encoding="utf-8")) if c.is_file() else {"shots": []}
        out.append(Location(d.name, g, c if c.is_file() else None, geo, cams))
    return out


def base_id(sid):
    """S070-ALT -> S070; the shot a variant belongs to (its first frame, its row in the shot list)."""
    return re.split(r"-", sid, maxsplit=1)[0]


def group_id(sid):
    """A shot and its -ALT share one answer on the review page."""
    return re.sub(r"-ALT$", "", sid)


def id_key(sid):
    m = re.match(r"^([A-Za-z]*)(\d+)(.*)$", sid)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else (sid, 0, "")


def read_rows(path):
    """shots.json or shot-inputs.json rows as a list of dicts (a {"shots": [...]} wrapper is accepted)."""
    p = Path(path)
    if not p.is_file():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        if data.get("_template"):   # an unfilled template is not a shot list
            return []
        data = data.get("shots") or data.get("rows") or []
    if isinstance(data, dict):   # documentary shape: {"shots": {"D01": {...}}}
        data = [dict(v, id=v.get("id", k)) for k, v in data.items() if isinstance(v, dict)]
    if not isinstance(data, list):
        return []
    return [r for r in data if isinstance(r, dict) and r.get("id") and not r.get("_template")
            and not str(r["id"]).startswith("<")]


def compass_side(bearing):
    """The wall a lens looks at: N, E, S or W from the camera's compass bearing."""
    return "NESW"[int(((bearing % 360) + 45) // 90) % 4]


def angles(cam):
    import math
    (x, y, z), (tx, ty, tz) = cam["pos"], cam["target"]
    hd = math.hypot(tx - x, ty - y)
    tilt = math.degrees(math.atan2(tz - z, hd))
    if tilt <= -89.5 and cam.get("up"):
        bearing = math.degrees(math.atan2(cam["up"][0], cam["up"][1])) % 360
    else:
        bearing = math.degrees(math.atan2(tx - x, ty - y)) % 360 if hd > 0 else 0.0
    return {"bearing": bearing, "tilt": tilt, "top": tilt <= -89.5}


def indent_of(text):
    m = re.search(r"\n( +)\"", text)
    return len(m.group(1)) if m else 1


def write_json(path, obj, like=None):
    """Write beside the target and rename into place, keeping the file's own indent."""
    path = Path(path)
    ind = indent_of(like if like is not None else (path.read_text(encoding="utf-8") if path.exists() else "\n \""))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=ind, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


if __name__ == "__main__":
    print(__doc__)
