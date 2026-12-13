#!/usr/bin/env python3
"""The skills sweep: are the film skills intact, and does every part of this film have its skill?

The skills are written so that nothing is redone and no tokens are spent reinventing a solved problem. The sweep
makes every film use them. It runs when the written material is being finalised (treatment, scenario, shot list,
any written plan), before picture generation or production builds, and again whenever the treatment or the shot list changes
materially. Gate G4 fails without a current map (check_gates.py calls check_map below).

  check_skills.py                       1. the skills: every film- skill named in the film-director skill and its pipeline (and
                                           film-director itself) is installed, its copy matches its source, and
                                           every scripts/ path its SKILL.md names exists
  check_skills.py --map FILM            2. and 3. the map: 06-production/skills-map.json covers every shot and
                                           every stage, names a skill, a tool or reference that exists, and an
                                           agent for each; every gap is named and has the director's yes
  check_skills.py --map FILM --record   run both, then stamp the map: today's date, the skills result and the
                                           hashes of the written material it was made from, and write
                                           06-production/SKILLS-MAP.md from the JSON

Options:
  --skills-dir DIR   where the skills are installed (default: the folder this skill sits in, which is
                     the directory containing the installed skills for an installed copy)
  --source DIR       the film-skills source's skills/ folder, to compare against (default: the "Source:" line
                     install.sh writes into each copy's .film-skills marker; no comparison when there is none)
  --json             print the result as JSON

The map, 06-production/skills-map.json (paths from project.json "paths" when the film maps them elsewhere):

  {"swept": "YYYY-MM-DD",                         written by --record
   "skillsCheck": {"ok": true, "problems": []},   written by --record
   "inputs": {"<path>": "<sha256>", ...},         written by --record: treatment, working treatment, shot list,
                                                  shot-inputs; a later change to any of them makes the map stale
   "stages": ["cut", "review", "finish", "launch", "shorts"],   optional; these are the default
   "items": [
     {"id": "S010", "shots": ["S010", "S020"], "need": "lip sync", "what": "sung close-up",
      "skill": "film-seedance", "use": ["references/windows.md", "scripts/cut_window.py"], "agent": "takes lead"},
     {"id": "screens", "need": "screens", "skill": "film-graphics", "use": ["scripts/screens/"], "agent": "motion pass"},
     {"id": "cut", "stage": "cut", "skill": "film-conform", "use": ["scripts/render_cut.py"], "agent": "cut lead"},
     {"id": "porthole", "shots": ["S070"], "need": "round window", "gap": "no skill: new method",
      "checked": "earlier films' repos searched for ...: what was found", "director": "yes, DECISIONS.md 2026-12-06"}
   ]}

A shot is covered by an item whose "id" is the shot id or whose "shots" lists it. "use" paths are relative to the
named skill's folder and must exist there. A gap needs "checked" (what earlier films and skills were searched) and
"director" (his yes to a new method) before the gate passes.

Exit 0 when everything checked passes, 1 on any problem, 2 on a usage error. Standard library.

Examples:
  check_skills.py
  check_skills.py --map . --record
  check_skills.py --map new-film --json
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(HERE))

MARK = ".film-skills"
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}
DEFAULT_STAGES = ["cut", "review", "finish", "launch", "shorts"]
INPUT_KEYS = ["treatment", "shotList", "shotInputs", "shots"]


# ---------- 1. the skills ----------

def default_skills_dir():
    return HERE.parent.parent


def tree_hash(folder):
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f == MARK or f.endswith((".pyc", ".tmp")) or f == ".DS_Store":
                continue
            p = Path(dirpath) / f
            h.update(str(p.relative_to(folder)).encode() + b"\0")
            h.update(p.read_bytes())
    return h.hexdigest()


def routed_skills(skills_dir):
    director = Path(skills_dir) / "film-director" / "SKILL.md"
    if not director.is_file():
        return None
    text = director.read_text(encoding="utf-8")
    # The stage table moved out of the main file. A missing heading once silently
    # reduced this sweep to just the director and project skills.
    pipeline = director.parent / "references" / "pipeline.md"
    if pipeline.is_file():
        text += "\n" + pipeline.read_text(encoding="utf-8")
    names = set(re.findall(r"\bfilm-[a-z]+(?=[`/])", text)) | {"film-director", "film-project"}
    return sorted(names)


def marker(folder):
    m = folder / MARK
    if not m.is_file():
        return None
    out = {}
    for line in m.read_text(encoding="utf-8").splitlines():
        if ":" in line and not line.startswith("Installed by"):
            k, v = line.split(":", 1)
            out[k.strip().lower()] = v.strip()
        dm = re.search(r"on (\d{4}-\d{2}-\d{2})", line)
        if dm and "date" not in out:
            out["date"] = dm.group(1)
    return out


def named_scripts(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    return sorted(set(m.rstrip(".,;:)") for m in re.findall(r"(?<![\w/.-])scripts/[\w./-]+\.(?:py|sh|mjs|js)(?!\w|\.\w)", text)))


def check_skills(skills_dir=None, source=None):
    """Problems with the installed skills, and a per-skill status."""
    skills_dir = Path(skills_dir or default_skills_dir())
    names = routed_skills(skills_dir)
    if names is None:
        return [f"film-director is not installed in {skills_dir}"], {}
    probs, status = [], {}
    if len(names) <= 2:
        probs.append("film-director: no stage skills found in the pipeline or SKILL.md")
    for n in names:
        d = skills_dir / n
        st = {"installed": d.is_dir()}
        status[n] = st
        if not (d / "SKILL.md").is_file():
            probs.append(f"{n}: not installed in {skills_dir}")
            continue
        mk = marker(d)
        st["date"] = (mk or {}).get("date")
        src = Path(source) / n if source else (Path(mk["source"]) if mk and mk.get("source") else None)
        if src is not None:
            if not (src / "SKILL.md").is_file():
                probs.append(f"{n}: its source {src} is missing")
            elif src.resolve() != d.resolve():
                same = tree_hash(src) == tree_hash(d)
                st["matchesSource"] = same
                if not same:
                    probs.append(f"{n}: the installed copy differs from its source (installed {st['date'] or '?'}); "
                                 f"run the film-skills install.sh")
        for rel in named_scripts(d / "SKILL.md"):
            if not (d / rel).exists():
                other = [o for o in names if (skills_dir / o / rel).exists()]
                if not other:
                    probs.append(f"{n}: SKILL.md names {rel}, which does not exist")
    return probs, status


# ---------- 2. and 3. the map ----------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def layout(root):
    try:
        import film_layout
        return film_layout.Paths(Path(root))
    except Exception:
        return None


def rel_path(root, key, default):
    lp = layout(root)
    if lp is not None:
        try:
            return lp.rel(key)
        except Exception:
            pass
    return default


def map_paths(root):
    return (rel_path(root, "skillsMapJson", "06-production/skills-map.json"),
            rel_path(root, "skillsMap", "06-production/SKILLS-MAP.md"))


def input_files(root):
    root = Path(root)
    found = []
    defaults = {"treatment": "02-treatment/treatment.md", "shotList": "06-production/SHOT-LIST.md",
                "shotInputs": "06-production/shot-inputs.json", "shots": "06-production/shots.json"}
    for k in INPUT_KEYS:
        rel = rel_path(root, k, defaults[k])
        if (root / rel).is_file():
            found.append(rel)
    review = root / rel_path(root, "review", "03-review")
    working = sorted(review.glob("treatment-v*.md"), key=lambda p: [int(x) for x in re.findall(r"\d+", p.name)] or [0])
    working = [p for p in working if not p.name.endswith("-changes.md")]
    if working:
        found.append(str(working[-1].relative_to(root)))
    return found


def shot_rows(data):
    """The shot rows of a shots or shot-inputs file: a list, {"shots": [...]} or {"shots": {id: {...}}} (as
    film-director's check_provenance.py reads them)."""
    shots = data.get("shots", []) if isinstance(data, dict) else data
    if isinstance(shots, dict):
        shots = [dict(r, id=r.get("id", k)) for k, r in shots.items() if isinstance(r, dict)]
    return [r for r in shots if isinstance(r, dict)] if isinstance(shots, list) else []


def shot_ids(root):
    root = Path(root)
    ids = []
    try:
        import check_shot_list
        text = (root / rel_path(root, "shotList", "06-production/SHOT-LIST.md")).read_text(encoding="utf-8")
        _, shots = check_shot_list.read_shots(text)
        ids = [s["id"] for s in shots]
    except Exception:
        ids = []
    if not ids:
        for key, default in (("shotInputs", "06-production/shot-inputs.json"), ("shots", "06-production/shots.json")):
            p = root / rel_path(root, key, default)
            if p.is_file():
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                except ValueError:
                    continue   # check_gates.py reports the broken file
                if isinstance(data, dict) and data.get("_template"):
                    continue   # still the template
                rows = shot_rows(data)
                ids += [str(r.get("id")) for r in rows if r.get("id") and not r.get("_template")
                        and str(r.get("id")) not in ids]   # a documentary has both files: every shot counts
    return ids


def check_map(root, skills_dir=None, stale_ok=False):
    """Problems with the film's skills map. Used by check_gates.py at G4."""
    root = Path(root)
    skills_dir = Path(skills_dir or default_skills_dir())
    jrel, mrel = map_paths(root)
    jp = root / jrel
    if not jp.is_file():
        return [f"missing: {jrel} (run the skills sweep: film-project scripts/check_skills.py --map . --record)"]
    try:
        data = json.loads(jp.read_text(encoding="utf-8"))
    except ValueError as e:
        return [f"{jrel}: not valid JSON: {e}"]
    probs = []
    if not (root / mrel).is_file():
        probs.append(f"missing: {mrel} (written by check_skills.py --record)")
    items = data.get("items") or []
    if not items:
        probs.append(f"{jrel}: no items")
    covered, stages = set(), set()
    for i, it in enumerate(items):
        name = it.get("id") or f"item {i}"
        covered.add(str(it.get("id")))
        covered.update(str(x) for x in (it.get("shots") or []) if not isinstance(it.get("shots"), str))
        if it.get("stage"):
            stages.add(it["stage"])
        if it.get("gap"):
            if not it.get("checked"):
                probs.append(f"{name}: a gap without \"checked\" (search earlier films and the skills first)")
            if not it.get("director"):
                probs.append(f"{name}: a gap (\"{it['gap']}\") without the director's yes to a new method")
            continue
        skill = it.get("skill")
        if not skill:
            probs.append(f"{name}: no skill (or mark it \"gap\": \"no skill: new method\")")
            continue
        if not (skills_dir / skill / "SKILL.md").is_file():
            probs.append(f"{name}: skill {skill} is not in {skills_dir}")
            continue
        uses = it.get("use") or []
        uses = [uses] if isinstance(uses, str) else uses
        if not uses:
            probs.append(f"{name}: no \"use\" (the tool or reference of {skill} that covers it)")
        for u in uses:
            if not (skills_dir / skill / u).exists():
                probs.append(f"{name}: {skill}/{u} does not exist")
        if not it.get("agent"):
            probs.append(f"{name}: no agent (who loads {skill})")
    missing = [str(s) for s in shot_ids(root) if str(s) not in covered]
    if missing:
        probs.append(f"{len(missing)} shot(s) in no item: {', '.join(missing[:12])}")
    for st in data.get("stages") or DEFAULT_STAGES:
        if st not in stages:
            probs.append(f"no item for the stage \"{st}\"")
    sc = data.get("skillsCheck")
    if not sc:
        probs.append("the skills check was not recorded (check_skills.py --map . --record)")
    elif not sc.get("ok"):
        probs.append(f"the recorded skills check failed: {'; '.join(sc.get('problems', [])[:3])}")
    if not stale_ok:
        recorded = data.get("inputs") or {}
        if not recorded:
            probs.append("the map records no input hashes (check_skills.py --map . --record)")
        for rel in input_files(root):
            if rel not in recorded:
                probs.append(f"stale: {rel} is newer than the map (not among its inputs); re-run the sweep")
            elif sha256(root / rel) != recorded[rel]:
                probs.append(f"stale: {rel} changed since the sweep of {data.get('swept', '?')}; re-run the sweep")
    return probs


def write_md(root, data, out):
    L = ["<!-- generated by film-project scripts/check_skills.py --record from skills-map.json; edit the JSON -->",
         "", "# Skills map", "",
         f"Swept {data.get('swept')}. Skills check: {'passed' if (data.get('skillsCheck') or {}).get('ok') else 'FAILED'}.",
         "", "Made from: " + ", ".join(f"`{k}`" for k in data.get("inputs", {})), "",
         "Why: the skills are written so that nothing gets redone and no tokens are burned reinventing solved "
         "problems. Every agent loads the skill named here before working on its item.", "",
         "| Item | Shots or stage | Need | Skill | Tool or reference | Agent |", "|---|---|---|---|---|---|"]
    gaps = []
    for it in data.get("items", []):
        where = it.get("stage") or ", ".join(it.get("shots") or [it.get("id", "")])
        if it.get("gap"):
            gaps.append(it)
            continue
        uses = it.get("use") or []
        uses = [uses] if isinstance(uses, str) else uses
        L.append(f"| {it.get('id', '')} | {where} | {it.get('need', it.get('what', ''))} | `{it.get('skill')}` | "
                 + ", ".join(f"`{u}`" for u in uses) + f" | {it.get('agent', '')} |")
    L += ["", "## Gaps: no skill, new method", ""]
    if not gaps:
        L.append("None.")
    for it in gaps:
        L.append(f"- **{it.get('id')}** ({', '.join(it.get('shots') or [])}): {it.get('need', '')}. {it['gap']}. "
                 f"Checked: {it.get('checked', 'NOT YET')}. Director: {it.get('director', 'NOT YET ASKED')}.")
    probs = (data.get("skillsCheck") or {}).get("problems") or []
    if probs:
        L += ["", "## Skills check problems", ""] + [f"- {p}" for p in probs]
    text = "\n".join(L) + "\n"
    tmp = out.with_name(f".{out.name}.{os.getpid()}.part")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, out)


def record(root, skills_dir=None, source=None):
    root = Path(root)
    jrel, mrel = map_paths(root)
    jp = root / jrel
    data = json.loads(jp.read_text(encoding="utf-8"))
    sprobs, _ = check_skills(skills_dir, source)
    data["swept"] = datetime.date.today().isoformat()
    data["skillsCheck"] = {"ok": not sprobs, "problems": sprobs}
    data["inputs"] = {rel: sha256(root / rel) for rel in input_files(root)}
    tmp = jp.with_name(f".{jp.name}.{os.getpid()}.part")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, jp)
    write_md(root, data, root / mrel)
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", metavar="FILM", help="also check this film's skills map")
    ap.add_argument("--record", action="store_true", help="with --map: stamp the map and write SKILLS-MAP.md")
    ap.add_argument("--skills-dir", help="where the skills are installed")
    ap.add_argument("--source", help="the film-skills source's skills/ folder")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.record and not a.map:
        ap.error("--record needs --map FILM")
    sprobs, status = check_skills(a.skills_dir, a.source)
    mprobs = []
    if a.map:
        if a.record:
            if not (Path(a.map) / map_paths(a.map)[0]).is_file():
                print(f"no {map_paths(a.map)[0]} yet: write its items first (see --help)", file=sys.stderr)
                return 2
            record(a.map, a.skills_dir, a.source)
        mprobs = check_map(a.map, a.skills_dir)
    if a.json:
        print(json.dumps({"skills": status, "skillProblems": sprobs, "mapProblems": mprobs}, indent=1))
    else:
        print(f"skills: {len(status)} checked, {len(sprobs)} problem(s)")
        for p in sprobs:
            print("  - " + p)
        if a.map:
            print(f"map: {len(mprobs)} problem(s)" + (" (recorded)" if a.record else ""))
            for p in mprobs:
                print("  - " + p)
    return 1 if sprobs or mprobs else 0


if __name__ == "__main__":
    sys.exit(main())
