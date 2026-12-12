#!/usr/bin/env python3
"""package: check the film skills and write one zip per skill.

  python3 tools/package.py            sync shared files, check, write dist/<name>.zip
  python3 tools/package.py --check    sync and check only; write no zip
  python3 tools/package.py --share    also write the share bundle dist/share/film-skills.zip (below)

Steps
  1. Sync: every file in shared/ is copied over each skills/<name>/references/<same file name> that already
     exists (a skill that does not carry the file is left alone).
  2. Frontmatter: SKILL.md starts with YAML between two --- lines; name is lowercase letters, digits and
     hyphens, at most 64 characters, equal to the folder name; description is 1 to 1024 characters with no
     angle brackets; the body is under 500 lines. Printed as a table.
  3. Privacy: no home-folder paths (/home/, /Users/, and tilde paths into Projects, bin, or .claude outside its
     skills folder), email addresses, key-like strings or any word given with --forbid (repeatable,
     case-insensitive) anywhere under skills/. An upstream credit kept on purpose is allowed by the ALLOW list.
  4. Links: references/, templates/ and scripts/ paths named in a skill exist in that skill or in the sibling
     skill named on the same line; every `film-...` skill named exists.
  5. Short descriptions: every skill has SHARE-DESCRIPTION.txt beside its SKILL.md, one line of 1 to 200
     characters with no angle brackets. The Claude app (claude.ai and the desktop app) caps an uploaded skill's
     description at 200 characters; Claude Code allows about 1,536 and the API 1,024. SKILL.md keeps its long
     description, which Claude Code uses to decide when to load the skill; only the zips carry the short one.
  6. Zips: dist/<name>.zip with the folder <name>/ at the zip's root, without caches, for the Claude app
     (Customize > Skills > Upload a skill). In the zip, SKILL.md's description is replaced by the short one and
     SHARE-DESCRIPTION.txt is left out. Written beside the final name and renamed into place.
  7. With --share: dist/share/film-skills.zip, the bundle handed to someone who uploads skills in the Claude app:
     "Film skills/skills/<name>.zip" for every skill, README.md, and release/share/START-HERE.txt when it exists
     (the upload steps; private, edit it per recipient). Git-ignored; never part of a public tree.

Exit 0 when every check passes, 1 otherwise (no zip is written for a failing run).
Standard library; PyYAML is used when present, otherwise a simple reader for one-line values.
"""
import argparse, json, os, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS, SHARED, DIST = ROOT / "skills", ROOT / "shared", ROOT / "dist"
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}
SKIP_FILES = {".DS_Store", ".film-skills"}
TEXT = {".md", ".py", ".sh", ".mjs", ".js", ".json", ".tmpl", ".tsx", ".ts", ".html", ".csv", ".txt", ".toml", ""}
# (file suffix, text) pairs that the privacy check lets through: public upstream credits.
ALLOW = [("scripts/kit/README-UPSTREAM.md", "anabology")]
SHARE_FILE, SHARE_MAX = "SHARE-DESCRIPTION.txt", 200
PRIVATE = [
    ("home path", re.compile(r"/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|org|net|io|ai|dev|app|co|me|ua|uk|de|fr)\b")),
    ("key-like string", re.compile(r"\b(?:sk|pk|hf|ghp|xox[bp])[-_][A-Za-z0-9_-]{20,}|Bearer [A-Za-z0-9_.-]{20,}")),
    ("id", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")),
    # Private folders written with a tilde. ~/.claude/skills/ is allowed: it is where the skills install.
    ("private path", re.compile(r"~/(?:Projects|bin)/|~/\.claude/(?!skills/)")),
]


def files(skill):
    for dirpath, dirnames, filenames in os.walk(SKILLS / skill):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f in SKIP_FILES or f.endswith((".pyc", ".tmp")):
                continue
            yield pathlib.Path(dirpath) / f


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end < 0:
        return None, text
    raw, body = text[4:end], text[end + 4:]
    try:
        import yaml
        data = yaml.safe_load(raw)
    except ImportError:
        data = {}
        for line in raw.splitlines():
            m = re.match(r"([A-Za-z_-]+):\s*(.*)$", line)
            if m:
                data[m.group(1)] = m.group(2).strip().strip("\"'")
    except Exception as e:
        return {"_error": str(e).splitlines()[0]}, body
    return (data if isinstance(data, dict) else None), body


def sync_shared():
    n = 0
    if not SHARED.is_dir():
        return n
    for src in sorted(SHARED.iterdir()):
        for dst in sorted(SKILLS.glob(f"*/references/{src.name}")):
            if dst.read_bytes() != src.read_bytes():
                tmp = dst.with_suffix(dst.suffix + ".tmp")
                shutil.copyfile(src, tmp)
                os.replace(tmp, dst)
                n += 1
    return n


def check_frontmatter(skills):
    bad, rows = 0, []
    for s in skills:
        fm, body = frontmatter(SKILLS / s / "SKILL.md")
        problems = []
        if not fm or "_error" in fm:
            problems.append("no YAML frontmatter" if not fm else f"YAML: {fm['_error']}")
            name, desc = "", ""
        else:
            name, desc = str(fm.get("name") or ""), str(fm.get("description") or "")
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
                problems.append("name pattern")
            if name != s:
                problems.append("name is not the folder")
            if re.search(r"anthropic|claude", name):
                problems.append("reserved word in name")
            if not 1 <= len(desc) <= 1024:
                problems.append("description length")
            if "<" in desc or ">" in desc:
                problems.append("angle bracket in description")
            extra = set(fm) - {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
            if extra:
                problems.append(f"unexpected keys {sorted(extra)}")
        lines = body.count("\n")
        if lines > 500:
            problems.append("body over 500 lines")
        nfiles = sum(1 for _ in files(s))
        rows.append((s, len(name), len(desc), lines, nfiles, "ok" if not problems else "; ".join(problems)))
        bad += bool(problems)
    print(f"{'skill':<17}{'name':>5}{'descr':>7}{'body':>6}{'files':>7}  result")
    for r in rows:
        print(f"{r[0]:<17}{r[1]:>5}{r[2]:>7}{r[3]:>6}{r[4]:>7}  {r[5]}")
    return bad


def check_privacy(skills, forbid):
    bad = 0
    pats = PRIVATE + [(f"forbidden word '{w}'", re.compile(re.escape(w), re.I)) for w in forbid]
    for s in skills:
        for f in files(s):
            if f.suffix not in TEXT:
                continue
            rel = f.relative_to(SKILLS).as_posix()
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for what, pat in pats:
                    m = pat.search(line)
                    if m and not any(rel.endswith(a) and b.lower() in m.group(0).lower() for a, b in ALLOW):
                        print(f"privacy: {rel}:{n}: {what}: {m.group(0)}")
                        bad += 1
    return bad


def check_links(skills):
    bad = 0
    pat = re.compile(r"(?:(film-[a-z]+)/)?\b(references|templates|scripts)/([A-Za-z0-9_.\-/]+\.[A-Za-z0-9]+)")
    for s in skills:
        for f in files(s):
            if f.suffix not in TEXT or "/kit/" in f.as_posix():
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for m in pat.finditer(line):
                    other, kind, rel = m.group(1), m.group(2), m.group(3).rstrip(".")
                    cands = [other] if other else [s] + [x for x in skills if x in line and x != s]
                    if any((SKILLS / c / kind / rel).exists() for c in cands if c in skills):
                        continue
                    pre = line[:m.start()]
                    if pre.endswith("/") or "`claudia`" in line or "installed skill" in line:
                        continue  # a path inside a film project or another installed skill
                    print(f"link: {f.relative_to(SKILLS)}:{n}: {m.group(0)} not found in {', '.join(cands)}")
                    bad += 1
            if f.suffix == ".md":
                for m in re.finditer(r"`(film-[a-z]+)`", f.read_text(encoding="utf-8", errors="replace")):
                    if m.group(1) not in skills:
                        print(f"link: {f.relative_to(SKILLS)}: unknown skill {m.group(1)}")
                        bad += 1
    return bad


def short_description(skill):
    """The skill's description for the Claude app, or (None, problem)."""
    p = SKILLS / skill / SHARE_FILE
    if not p.is_file():
        return None, f"no {SHARE_FILE}: write the skill's description for the Claude app (at most {SHARE_MAX} characters)"
    lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    if len(lines) != 1:
        return None, f"{SHARE_FILE} must be exactly one line (it has {len(lines)})"
    d = lines[0].strip()
    if len(d) > SHARE_MAX:
        return None, f"{SHARE_FILE} is {len(d)} characters; the Claude app allows at most {SHARE_MAX}: shorten it"
    if "<" in d or ">" in d:
        return None, f"{SHARE_FILE} has an angle bracket"
    return d, None


def check_share(skills):
    bad = 0
    for s in skills:
        d, why = short_description(s)
        if why:
            print(f"share: {s}: {why}")
            bad += 1
    return bad


def share_skill_md(skill, short):
    """SKILL.md with its frontmatter description replaced by the short one; checked by parsing it again."""
    text = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
    end = text.find("\n---", 4)
    head, rest = text[:end], text[end:]
    new_head, n = re.subn(r"(?m)^description:.*$", lambda m: "description: " + json.dumps(short, ensure_ascii=False), head)
    if n != 1:
        raise SystemExit(f"share: {skill}: SKILL.md's description is not one line; cannot replace it")
    out = new_head + rest
    tmp = DIST / f".{skill}.SKILL.md.check"
    tmp.write_text(out, encoding="utf-8")
    try:
        fm, _ = frontmatter(tmp)
    finally:
        tmp.unlink()
    if not fm or fm.get("description") != short or fm.get("name") != skill:
        raise SystemExit(f"share: {skill}: the replaced frontmatter does not read back; check SKILL.md")
    return out


def write_zip(skill):
    DIST.mkdir(exist_ok=True)
    out = DIST / f"{skill}.zip"
    tmp = DIST / f".{skill}.zip.tmp"
    short, why = short_description(skill)
    if why:
        raise SystemExit(f"share: {skill}: {why}")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files(skill):
            if f.name == SHARE_FILE and f.parent == SKILLS / skill:
                continue
            arc = f.relative_to(SKILLS).as_posix()
            if arc == f"{skill}/SKILL.md":
                z.writestr(zipfile.ZipInfo.from_file(f, arc), share_skill_md(skill, short),
                           compress_type=zipfile.ZIP_DEFLATED)
            else:
                z.write(f, arc)
    os.replace(tmp, out)
    return out


def write_share_bundle(skills):
    out_dir = DIST / "share"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "film-skills.zip"
    tmp = out_dir / ".film-skills.zip.tmp"
    top = "Film skills"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for s in skills:
            z.write(DIST / f"{s}.zip", f"{top}/skills/{s}.zip")
        z.write(ROOT / "README.md", f"{top}/README.md")
        start = ROOT / "release" / "share" / "START-HERE.txt"
        if start.is_file():
            z.write(start, f"{top}/START-HERE.txt")
    os.replace(tmp, out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check only; write no zip")
    ap.add_argument("--share", action="store_true", help="also write dist/share/film-skills.zip, the bundle for the Claude app")
    ap.add_argument("--forbid", action="append", default=[], metavar="WORD",
                    help="a word that must not appear in any skill (a personal name, a machine name); repeatable")
    a = ap.parse_args()
    skills = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())
    for p in SKILLS.rglob("__pycache__"):
        shutil.rmtree(p, ignore_errors=True)
    n = sync_shared()
    print(f"shared files copied into skills: {n}\n")
    bad = check_frontmatter(skills)
    print()
    bad += check_privacy(skills, a.forbid)
    bad += check_links(skills)
    bad += check_share(skills)
    if bad:
        print(f"\n{bad} problem(s); no zip written")
        sys.exit(1)
    print(f"{len(skills)} skills: frontmatter, privacy, links and short descriptions pass")
    if not a.check:
        print()
        for s in skills:
            out = write_zip(s)
            print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} kB")
        if a.share:
            out = write_share_bundle(skills)
            print(f"\n{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} kB (the bundle for the Claude app)")
    elif a.share:
        print("--share needs a build: run without --check")


if __name__ == "__main__":
    main()
