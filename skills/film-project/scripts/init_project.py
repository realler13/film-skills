#!/usr/bin/env python3
"""Create a film project in the folder standard numbered-v1: the numbered tree, a README in every folder, and every
package document from the templates.

The tree comes from templates/layout.json (the standard; references/layout.md explains it): 00-brief to 15-buffer,
their standard subfolders, and the machinery (src/, public/, tools/, checkpoints/). Every folder gets a README.md
saying what goes there, who writes it and what is never done there. The root gets AGENTS.md (the rules every agent
reads: the folder rule, the visual-check rule), CLAUDE.md (which imports AGENTS.md), LAYOUT.md (generated from
layout.json), README.md, HANDOFF.md, DECISIONS.md, project.json (with "layout" and the full "paths" map), MEDIA.md,
.gitignore and the project story file. Documents go to their stage folders: 00-brief/brief.md,
02-treatment/treatment.md, 01-song/SONG.md, 03-review/analysis/CUES.md, 05-research/RESEARCH.md,
06-production/SHOT-LIST.md and the rest.

It refuses a folder that exists and is not empty, and changes nothing. With --fill it writes only the folders and
files that are missing into an existing project and never overwrites one (every write opens the file in exclusive
mode). Run check_layout.py on the result.

Variants:
  (default)        a generated film: song, treatment, research, cues, shot list, cast and props, catalog,
                   shot inputs, the model book, sheets, first frames, takes, cut, notes, final, Shorts, Buffer
  --code-only      a film made in code (film 5): 07-sheets, 08-frames and 09-takes hold only a README; a code build
                   brief in 06-production/tasks/ replaces sheets and stills
  --documentary    a film led by real material: 06-production/shots.json with provenance, 04-archive/SOURCES.md,
                   consent records in 04-archive/consent/

Standard library only. Templates are read from ../templates beside this script (or --templates DIR). The first
conversation questions are copied from the film-director skill when it is installed beside this one.

Examples:
  init_project.py new-film --title "New Film" --slug new-film
  init_project.py new-film --title "New Film" --slug new-film --code-only --fps 30
  init_project.py . --title "New Film" --slug new-film --fill
  init_project.py new-film --title "New Film" --slug new-film --public --story-file STORY.md --dry-run
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import film_layout  # noqa: E402

KINDS = {
    "sung": "sung (music video)",
    "spoken": "spoken or narrated",
    "archive": "archive-led (documentary)",
    "mixed": "mixed (real material with generated or reconstructed shots)",
}

BRIEF = """# Brief

Folder `00-brief/`: the director's ask as received. A new version goes beside this file as `brief-vNN.md`.

<!-- template: paste the director's ask, then delete this line. -->

The director's ask, verbatim. Paste it exactly as written; add later asks below with their date. Never tidy it.

## {date}

>
"""

CHAR_README = """# Characters

<!-- template: fill the index, then delete this line. -->

Folder `06-production/cast/`. One file per role in the shot list, `NN-<role>.md`, plus `SCALE.md` (heights and
builds on one floor); dated canon pulls of an existing character in `canon/<name>/`. The templates are in the
film-characters skill (character-bible.md.tmpl, SCALE.md.tmpl). Every role named in `06-production/SHOT-LIST.md`
has a file here; a cut role keeps its file, marked retired. Written by the lead using the templates.

| File | Role | Catalog ids | Shots |
|---|---|---|---|
| <01-role.md> | <role> | <C01> | <S010> |
"""

LOC_README = """# Locations

<!-- template: fill the index, then delete this line. -->

One file per set group, `NN-<place>.md`, each with a coordinate origin, marks in metres and what must survive a
cut; `props.md` is the measured prop table; a measured plan per set in `plans/<SET>.svg` where blocking matters.
The templates are in the film-characters skill (location-bible.md.tmpl, props-bible.md.tmpl). Every view is named
by the direction the lens looks. Folder `06-production/locations/`; written by the lead.

| Set group | Sets (catalog ids) | Master and dimensions | Coverage (setups) |
|---|---|---|---|
| <L01> | <SET> | <W x D x H m> | <SU01> |
"""

BUILD_BRIEF = """# Code build brief · {title}, code-only film

<!-- template: replace every angle-bracket part, then delete this line. -->

Writer: production lead, <date>. Self-contained: the builder reads this, then the look spec and the shots it is building.

## Fixed facts

- Picture: <W>x<H>, {fps} fps, <frames> frames. Frame n shows master time t = n / {fps}.
- Sound: `01-song/media/<file>.wav`; never written to.
- Clock: master seconds in `06-production/SHOT-LIST.md` are authoritative; IN inclusive, OUT exclusive.
- Everything is code: <engine>. No image or video generation, no external textures. Fonts: <files and licences>.
- Determinism: nothing reads wall-clock time or an unseeded random; every frame is a pure function of t.

## Do not touch

<The approved documents, audio and artwork.>

## Where the build lives (folder standard numbered-v1, LAYOUT.md)

- Source: `src/pieces/<piece>/` (one exclusive folder per build), its data in `src/pieces/<piece>/data/`.
- Spec, reviews and determinism records: `10-code/<piece>/`. Renders: `10-code/out/<piece>-vNN/` (git-ignored).
- Nothing else is created; run `check_layout.py .` before handing the build back.

<Modules inside src/pieces/<piece>/.>

## Step 1 · Data first

<Timeline and beat data from the shot list and the WAV, with the expected counts.>

## Step 2 · Renderer skeleton, then the first sequence end to end

<The sequence to build first and the stills to render for review.>

## Acceptance checks

<Timeline, frame count, sync at each story-beat cut, determinism (a re-render of a range gives identical frame
hashes), no runtime media other than the listed files.>
"""

CODE_CHARACTERS = """# Characters (code-only film)

<!-- template: replace every angle-bracket part, then delete this line. -->

The cast at a glance, scale against one shared object, and the rig contract every character module follows.

| Character | Height | Silhouette and palette | Rig clips |
|---|---|---|---|
| <name> | <m> | <shape, colours> | <idle, walk, react> |
"""

SOURCES = """# Sources

<!-- template: replace every angle-bracket part, then delete this line. -->

Log every real clip, photograph and recording before editing it. Follow film-director section 6 and
keep `sources.csv` beside this file. Each source has its folder `04-archive/<source-id>/` with `cue.md` and the
material in `media/` (git-ignored). The source id in each file name is the key every later step keeps.
"""


ROOT_README = """# {title}

<!-- template: fill this start page for people, then delete this line. -->

`{slug}` is a film; kind: {kind}; variant: {variant}. <What it is, for whom, where it stands.>

Every agent reads `AGENTS.md` first. The folders follow the standard in `LAYOUT.md` (numbered-v1): one numbered
folder per stage, from `00-brief/` to `15-buffer/`.

## Pages

<Links to the generated pages in each stage's pages/ folder.>
"""


def readme_for(rel, entry, std, variant):
    """The README.md of one folder, in the fixed short form of references/layout.md section 4."""
    roles = std["roles"]
    top = rel.split("/")[0]
    if variant == "code-only" and top in ("07-sheets", "08-frames", "09-takes"):
        return f"# {rel}\n\nNot used: code only. Everything on screen is code (src/pieces/, 10-code/).\n"
    who = "; ".join(roles.get(w, w) for w in entry.get("writers", [])) or "not recorded"
    never = [roles.get(w, w) for w in entry.get("neverWrites", [])]
    lines = []
    sr = std.get("stageReadmes", {}).get(rel)
    if sr:
        lines.append(f"# {rel}  ({sr['title']})")
    else:
        lines.append(f"# {rel}")
    lines.append("")
    holds = re.sub(r"^stage \d+: ", "", entry.get("purpose", ""))
    lines.append(f"Holds: {holds}")
    lines.append(f"Written by: {who}")
    rules = []
    if never:
        rules.append("written by " + ", ".join(never))
    if sr and sr.get("never"):
        rules.append(sr["never"])
    rules.append("write outside the folder standard (LAYOUT.md)")
    lines.append("Never: " + "; ".join(rules))
    kids = [f["path"][len(rel) + 1:] + "/" for f in std["folders"]
            if f["path"].startswith(rel + "/") and f.get("ignored")]
    if entry.get("ignored"):
        lines.append("Ignored media: this whole folder (git-ignored; MEDIA.md lists it)")
    elif kids:
        lines.append("Ignored media: " + ", ".join(kids))
    if entry.get("generated"):
        lines.append("Generated: yes, by the builder named on each file's first line; never edit by hand")
    if sr:
        lines.append(f"Names: {sr['names']}")
        lines.append(f"Done when: {sr['doneWhen']}")
    lines.append("")
    lines.append("Read AGENTS.md first. Run check_layout.py before saying the work here is finished.")
    return "\n".join(lines) + "\n"


def tree_for(std, variant):
    """Folders to create: every standard folder without a wildcard, minus node_modules; code-only skips the
    subfolders of 07, 08 and 09."""
    out = []
    for f in std["folders"]:
        rel = f["path"]
        if "*" in rel or rel == "node_modules":
            continue
        top = rel.split("/")[0]
        if variant == "code-only" and "/" in rel and top in ("07-sheets", "08-frames", "09-takes"):
            continue
        out.append((rel, f))
    return out


def fill(text, values, as_json=False):
    def sub(m):
        key = m.group(1)
        if key not in values:
            return m.group(0)
        v = values[key]
        if as_json and isinstance(v, str):
            return json.dumps(v, ensure_ascii=False)[1:-1]
        return str(v)
    return re.sub(r"\{\{([A-Z_]+)\}\}", sub, text)


def size(s, ap, flag):
    m = re.fullmatch(r"(\d+)x(\d+)", s)
    if not m:
        ap.error(f"{flag} must look like 1920x1080")
    return int(m.group(1)), int(m.group(2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="the project folder to create (must be missing or empty, unless --fill)")
    ap.add_argument("--title", required=True, help="the film's working title")
    ap.add_argument("--slug", required=True, help="short lower-case name used in file names, e.g. new-film")
    ap.add_argument("--kind", choices=sorted(KINDS), default=None, help="what kind of film (default: sung; archive for --documentary)")
    var = ap.add_mutually_exclusive_group()
    var.add_argument("--code-only", action="store_true", help="a film made in code: build brief, no sheets or stills")
    var.add_argument("--documentary", action="store_true", help="a film led by real material")
    ap.add_argument("--fps", type=int, default=30, help="frame rate of the plan and the cut (default: 30)")
    ap.add_argument("--stills", default="1920x1080", metavar="WxH", help="first-frame size (default: 1920x1080)")
    ap.add_argument("--cut", default="1280x720", metavar="WxH", help="size of every cut before the final (default: 1280x720)")
    ap.add_argument("--master", default="3840x2160", metavar="WxH", help="final master size (default: 3840x2160)")
    ap.add_argument("--story-file", default="PROJECT-STORY.md",
                    help="name of the plain-language project story file (default: PROJECT-STORY.md)")
    ap.add_argument("--public", action="store_true",
                    help="the repository will be public: the story file is git-ignored and stays local")
    ap.add_argument("--scratch", metavar="DIR", help="a scratch folder on disk outside the project (created if missing)")
    ap.add_argument("--templates", metavar="DIR", help="template folder (default: ../templates beside this script)")
    ap.add_argument("--fill", action="store_true", help="write only the missing files into an existing project")
    ap.add_argument("--dry-run", action="store_true", help="print what would be written; write nothing")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.slug):
        ap.error("--slug must be lower-case letters, digits and hyphens")
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.md", a.story_file):
        ap.error("--story-file must be a plain .md file name")
    sw, sh = size(a.stills, ap, "--stills")
    cw, ch = size(a.cut, ap, "--cut")
    mw, mh = size(a.master, ap, "--master")
    variant = "code-only" if a.code_only else "documentary" if a.documentary else "generated"
    kind = a.kind or ("archive" if a.documentary else "sung")

    here = Path(__file__).resolve().parent
    tdir = Path(a.templates) if a.templates else here.parent / "templates"
    project = Path(a.project).expanduser()
    scratch = Path(a.scratch).expanduser() if a.scratch else None
    if scratch is not None:
        try:
            scratch.resolve().relative_to(project.resolve())
            print("error: --scratch must be outside the project", file=sys.stderr)
            return 2
        except ValueError:
            pass

    if project.exists() and not project.is_dir():
        print(f"error: {project} is a file", file=sys.stderr)
        return 2
    if project.is_dir() and any(project.iterdir()) and not a.fill:
        print(f"refusing: {project} is not empty (nothing was written). Use --fill to add only missing files.",
              file=sys.stderr)
        return 1

    values = {
        "TITLE": a.title, "SLUG": a.slug, "KIND": KINDS[kind], "KIND_KEY": kind, "VARIANT": variant,
        "FPS": a.fps, "STILL_W": sw, "STILL_H": sh, "CUT_W": cw, "CUT_H": ch, "MASTER_W": mw, "MASTER_H": mh, "WIDTH": cw, "HEIGHT": ch,
        "DATE": datetime.date.today().isoformat(), "STORY_FILE": a.story_file,
        "STORY_IGNORE": f"# the project story file stays local in a public repository\n{a.story_file}" if a.public else "",
        "SCRATCH": str(scratch) if scratch else "<a folder on disk, outside the project>",
    }

    def t(name, as_json=False):
        p = tdir / name
        if not p.is_file():
            raise FileNotFoundError(p)
        return fill(p.read_text(encoding="utf-8"), values, as_json)

    std = film_layout.standard()
    P = film_layout.paths(None)
    try:
        files = {
            P["agents"]: t("AGENTS.md.tmpl"),
            P["claudeMd"]: t("CLAUDE.md.tmpl"),
            P["layoutMd"]: t("LAYOUT.md.tmpl"),
            P["readme"]: ROOT_README.format(title=a.title, slug=a.slug, kind=KINDS[kind], variant=variant),
            P["handoff"]: t("HANDOFF.md.tmpl"),
            P["decisions"]: t("DECISIONS.md.tmpl"),
            P["projectJson"]: t("project.json.tmpl", as_json=True),
            P["mediaMd"]: t("MEDIA.md.tmpl"),
            ".gitignore": t("gitignore.tmpl"),
            a.story_file: t("PROJECT-STORY.md.tmpl"),
            P["brief"]: BRIEF.format(date=values["DATE"]),
            P["treatment"]: t("TREATMENT.md.tmpl"),
            P["research"]: t("RESEARCH.md.tmpl"),
            P["cues"]: t("CUES.md.tmpl"),
            P["shotListRules"]: t("shot-list-rules.json.tmpl", as_json=True),
            P["shotList"]: t("SHOT-LIST.md.tmpl"),
            P["shotListBrief"]: t("shot-list-brief.md.tmpl"),
        }
        # the world book starts with the project and grows at every stage (director, 13 Dec 2026: "for the skill we
        # need to have it from the get go"); film-finish owns its template and builds the pages at G11
        world_tmpl = tdir.parent.parent / "film-finish" / "templates" / "world.json.tmpl"
        if world_tmpl.is_file():
            files[P["world"]] = fill(world_tmpl.read_text(encoding="utf-8"), values, True).replace(
                "<Film title>", json.dumps(a.title, ensure_ascii=False)[1:-1])
        else:
            print(f"note: {world_tmpl} not found: copy film-finish's world.json.tmpl to {P['world']} by hand", file=sys.stderr)
        if kind == "sung":
            files[P["songDoc"]] = t("SONG.md.tmpl")
        if variant == "generated":
            files[P["castAndProps"]] = t("CAST-AND-PROPS.md.tmpl")
            files[P["catalog"]] = t("catalog.json.tmpl", as_json=True)
            files[P["shotInputs"]] = t("shot-inputs.json.tmpl", as_json=True)
            files[P["castReadme"]] = CHAR_README
            files[P["locationsReadme"]] = LOC_README
        elif variant == "code-only":
            files[P["buildBrief"]] = BUILD_BRIEF.format(title=a.title, fps=a.fps)
            files[P["castReadme"]] = CODE_CHARACTERS
        else:
            files[P["shots"]] = t("shots.json.tmpl", as_json=True)
            files[P["sourcesMd"]] = SOURCES
            files[P["castReadme"]] = CHAR_README
    except FileNotFoundError as e:
        print(f"error: template not found: {e}", file=sys.stderr)
        return 2

    pj = json.loads(files[P["projectJson"]])
    pj["layout"] = std["layout"]
    pj["paths"] = dict(P)
    if variant != "generated":
        # code-only: nothing generated; documentary: set it to true when the film has reconstruction shots,
        # and add 06-production/catalog.json and shot-inputs.json from this skill's templates (G4 then needs them)
        pj["generatedShots"] = False
    files[P["projectJson"]] = json.dumps(pj, indent=2, ensure_ascii=False) + "\n"
    first = here.parent.parent / "film-director" / "templates" / "first-conversation.md"
    if first.is_file():
        files[P["firstConversation"]] = first.read_text(encoding="utf-8")

    tree = tree_for(std, variant)
    for rel, entry in tree:
        readme = f"{rel}/README.md"
        if readme not in files:
            files[readme] = readme_for(rel, entry, std, variant)

    for rel, text in files.items():
        if rel.endswith(".json"):
            try:
                json.loads(text)
            except ValueError as e:
                print(f"error: {rel} is not valid JSON after filling: {e}", file=sys.stderr)
                return 2

    verb = "would create" if a.dry_run else "created"
    for rel, _ in tree:
        d = project / rel
        if not d.is_dir():
            if not a.dry_run:
                d.mkdir(parents=True, exist_ok=True)
            print(f"{verb} folder  {rel}/")
    for rel, text in files.items():
        dest = project / rel
        if dest.exists():
            print(f"kept            {rel} (already there)")
            continue
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "x", encoding="utf-8") as f:  # exclusive: never overwrite
                f.write(text)
        print(f"{verb} file    {rel}")
    if scratch is not None and not scratch.is_dir():
        if not a.dry_run:
            scratch.mkdir(parents=True, exist_ok=True)
        print(f"{verb} scratch {scratch}")

    print()
    print(f"variant: {variant}, layout {std['layout']}. Next: run check_layout.py on the project, paste the")
    print(f"director's ask into {P['brief']}, ask the first conversation's questions ({P['firstConversation']}),")
    print("record the answers in DECISIONS.md, then run check_gates.py on the project.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
