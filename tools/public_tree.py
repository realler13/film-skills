#!/usr/bin/env python3
"""public_tree: write a clean copy of this repository that is safe to publish, and scan it.

  python3 tools/public_tree.py OUTDIR [--forbid WORD ...] [--forbid-file FILE] [--check]
  python3 tools/public_tree.py OUTDIR --skill film-festivals [--forbid-file FILE]   a skill with its own repository

Copies only what ships: skills/, shared/, tools/, dist/*.zip, install.sh, README.md, CHANGELOG.md, LICENSE and
LICENSE-TEXT.md when they exist (LICENSE-PROPOSAL.md only while there is no LICENSE yet), MEDIA.md and
.gitignore. It never copies research/, release/, plan.json, PUBLISHING.md, DENIS.md, .git or caches.

Then it scans every text file in the copy, and every text file inside every zip, for: a home-folder path (also
tilde paths into Projects, bin, or .claude outside its skills folder), an
e-mail address, a key-like string, an id that looks like a session or account id, a session link, and any word
given with --forbid (case-insensitive; repeat it for private names, private repository names, machine names).
The public credits kept on purpose are listed in ALLOW.

OUTDIR must not exist or must be empty. --check scans the files in place and writes nothing.
Exit 0 when the scan is clean, 1 on any finding, 2 on a usage error. Standard library.

Before copying, every skill must have its SHARE-DESCRIPTION.txt (at most 200 characters, the Claude app's limit)
and every dist/<name>.zip must carry exactly that description in its SKILL.md: a stale or missing zip stops the
run with the command that fixes it (python3 tools/package.py).

The copy has no git history: run "git init" in it and push it to a new repository.
"""
import argparse, io, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHIP_DIRS = ["skills", "shared", "tools"]
SHIP_FILES = ["install.sh", "AGENTS.md", "README.md", "CHANGELOG.md", "LICENSE-PROPOSAL.md", "LICENSE", "LICENSE-TEXT.md", "MEDIA.md",
              ".gitignore"]
# Skills published in their own repository (director, 12 Dec 2026: the festival pack gets its own repo). They stay
# in this private working copy and are left out of the film-skills tree; --skill NAME writes their own tree.
OWN_REPO = {"film-festivals"}
NEVER = {"research", "release", "plan.json", "PUBLISHING.md", "DENIS.md", ".git", "__pycache__", "node_modules", ".film-skills"}
TEXT = {".md", ".py", ".sh", ".mjs", ".js", ".json", ".tmpl", ".tsx", ".ts", ".html", ".csv", ".txt", ".toml", ""}
PRIVATE = [
    ("home path", re.compile(r"/home/[A-Za-z0-9_.-]+|/Users/[A-Za-z0-9_.-]+")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|org|net|io|ai|dev|app|co|me|ua|uk|de|fr)\b")),
    ("key-like string", re.compile(r"\b(?:sk|pk|hf|ghp|xox[bp])[-_][A-Za-z0-9_-]{20,}|Bearer [A-Za-z0-9_.-]{20,}")),
    ("id", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")),
    # Private folders written with a tilde. ~/.claude/skills/ is allowed: it is where the skills install.
    ("private path", re.compile(r"~/(?:Projects|bin)/|~/\.claude/(?!skills/)")),
    ("session link", re.compile(r"claude\.ai/code/session|session_[0-9A-Za-z]{16,}")),
    ("private repository", re.compile(r"git@github\.com:|github\.com/[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", re.I)),
]
# (path suffix, text) pairs let through: public upstream credits.
# The repository's own public address, Anthropic's public skills repository and HeyGen's public HyperFrames
# repository (named in film-code) are let through by PUBLIC_URLS.
ALLOW = [("scripts/kit/README-UPSTREAM.md", "anabology"), ("scripts/kit/README-UPSTREAM.md", "github.com/")]
PUBLIC_URLS = ("github.com/realler13/film-skills", "github.com/realler13/film-festivals", "github.com/remotion-dev/remotion", "github.com/anthropics/skills", "github.com/heygen-com/hyperframes")


def scan_text(label, text, pats):
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        for what, pat in pats:
            m = pat.search(line)
            if m and what == "private repository" and m.group(0).lower().rstrip(".") in (
                    PUBLIC_URLS + tuple(u + ".git" for u in PUBLIC_URLS)):
                continue
            if m and not any(label.endswith(a) and b.lower() in m.group(0).lower() for a, b in ALLOW):
                hidden = what.startswith("forbidden word (")   # from --forbid-file: never print the word
                found.append(f"{label}:{n}: {what}" + ("" if hidden else f": {m.group(0)}"))
    return found


def scan_tree(base, pats):
    found, n = [], 0
    for f in sorted(base.rglob("*")):
        if not f.is_file() or any(part in NEVER for part in f.relative_to(base).parts):
            continue
        rel = f.relative_to(base).as_posix()
        if f.suffix == ".zip":
            with zipfile.ZipFile(f) as z:
                for name in z.namelist():
                    if pathlib.PurePosixPath(name).suffix in TEXT and not name.endswith("/"):
                        n += 1
                        found += scan_text(f"{rel}!{name}", z.read(name).decode("utf-8", "replace"), pats)
        elif f.suffix in TEXT:
            n += 1
            found += scan_text(rel, f.read_text(encoding="utf-8", errors="replace"), pats)
    return found, n


SHARE_FILE, SHARE_MAX = "SHARE-DESCRIPTION.txt", 200


def check_share(only=None):
    """Problems with the short descriptions and the zips that must carry them."""
    probs = []
    for d in sorted((ROOT / "skills").iterdir()):
        if not (d / "SKILL.md").is_file() or (only and d.name not in only) or (not only and d.name in OWN_REPO):
            continue
        sf = d / SHARE_FILE
        if not sf.is_file():
            probs.append(f"{d.name}: no {SHARE_FILE} (the Claude app's description, at most {SHARE_MAX} characters)")
            continue
        short = sf.read_text(encoding="utf-8").strip()
        if not short or "\n" in short or len(short) > SHARE_MAX:
            probs.append(f"{d.name}: {SHARE_FILE} must be one line of 1 to {SHARE_MAX} characters (it is {len(short)})")
            continue
        z = ROOT / "dist" / f"{d.name}.zip"
        if not z.is_file():
            probs.append(f"{d.name}: dist/{d.name}.zip is missing")
            continue
        with zipfile.ZipFile(z) as zf:
            try:
                text = zf.read(f"{d.name}/SKILL.md").decode("utf-8")
            except KeyError:
                probs.append(f"{d.name}: dist/{d.name}.zip has no SKILL.md")
                continue
        m = re.search(r"(?m)^description:\s*(.*)$", text.split("\n---", 1)[0])
        desc = m.group(1).strip() if m else ""
        if desc.startswith('"'):
            import json
            try:
                desc = json.loads(desc)
            except ValueError:
                pass
        if desc != short:
            probs.append(f"{d.name}: dist/{d.name}.zip does not carry the short description ({len(desc)} characters)")
    return probs


def _own_repo(rel):
    parts = rel.parts
    return (len(parts) > 1 and parts[0] == "skills" and parts[1] in OWN_REPO) or (
        parts[0] == "dist" and rel.stem in OWN_REPO)


def ship_list():
    for d in SHIP_DIRS:
        for f in sorted((ROOT / d).rglob("*")):
            rel = f.relative_to(ROOT)
            if f.is_file() and not any(p in NEVER for p in rel.parts) and f.suffix != ".pyc" and not _own_repo(rel):
                yield f
    for f in sorted((ROOT / "dist").glob("*.zip")):
        if not _own_repo(f.relative_to(ROOT)):
            yield f
    for name in SHIP_FILES:
        if name == "LICENSE-PROPOSAL.md" and (ROOT / "LICENSE").is_file():
            continue  # the proposal has done its work once a licence is chosen
        if (ROOT / name).is_file():
            yield ROOT / name


def skill_ship_list(name):
    """(source, path in the skill's own repository): the skill folder, its zip, README, LICENSE, .gitignore."""
    base = ROOT / "skills" / name
    for f in sorted(base.rglob("*")):
        if f.is_file() and not any(p in NEVER for p in f.relative_to(base).parts) and f.suffix != ".pyc":
            yield f, pathlib.Path(name) / f.relative_to(base)
    yield ROOT / "dist" / f"{name}.zip", pathlib.Path("dist") / f"{name}.zip"
    yield ROOT / "release" / "repos" / name / "README.md", pathlib.Path("README.md")
    yield ROOT / "LICENSE", pathlib.Path("LICENSE")
    yield ROOT / ".gitignore", pathlib.Path(".gitignore")


def forbid_file(path):
    """Words from a private file, one per line (# starts a comment). Findings name the file and line, never the
    word, so a secret title can be checked without being printed."""
    pats = []
    for n, line in enumerate(pathlib.Path(path).expanduser().read_text(encoding="utf-8").splitlines(), 1):
        w = line.split("#", 1)[0].strip() if not line.lstrip().startswith("#") else ""
        if w:
            pats.append((f"forbidden word ({pathlib.Path(path).name} line {n})", re.compile(re.escape(w), re.I)))
    return pats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--forbid", action="append", default=[], metavar="WORD")
    ap.add_argument("--forbid-file", action="append", default=[], metavar="FILE",
                    help="private words, one per line; findings show the file and line, not the word")
    ap.add_argument("--check", action="store_true", help="scan the shipping files in place; write nothing")
    ap.add_argument("--skill", choices=sorted(OWN_REPO), help="write the tree of a skill that has its own repository")
    a = ap.parse_args()
    pats = PRIVATE + [(f"forbidden word '{w}'", re.compile(re.escape(w), re.I)) for w in a.forbid if w.strip()]
    for ff in a.forbid_file:
        pats += forbid_file(ff)
    share = check_share({a.skill} if a.skill else None)
    if share:
        for p in share:
            print("share:", p, file=sys.stderr)
        print("public_tree: fix the short descriptions, then rebuild the zips: python3 tools/package.py", file=sys.stderr)
        return 1
    pairs = list(skill_ship_list(a.skill)) if a.skill else [(f, f.relative_to(ROOT)) for f in ship_list()]
    missing = [str(src.relative_to(ROOT)) for src, _ in pairs if not src.is_file()]
    if missing:
        print("public_tree: missing " + ", ".join(missing), file=sys.stderr)
        return 2
    files = [src for src, _ in pairs]
    if a.check:
        found, n = [], 0
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            if f.suffix == ".zip":
                with zipfile.ZipFile(f) as z:
                    for name in z.namelist():
                        if pathlib.PurePosixPath(name).suffix in TEXT and not name.endswith("/"):
                            n += 1
                            found += scan_text(f"{rel}!{name}", z.read(name).decode("utf-8", "replace"), pats)
            elif f.suffix in TEXT:
                n += 1
                found += scan_text(rel, f.read_text(encoding="utf-8", errors="replace"), pats)
    else:
        if not a.outdir:
            print("public_tree: give an output folder, or --check", file=sys.stderr)
            return 2
        out = pathlib.Path(a.outdir).expanduser().resolve()
        if ROOT == out or ROOT in out.parents:
            print("public_tree: the output folder must be outside this repository", file=sys.stderr)
            return 2
        if out.exists() and any(out.iterdir()):
            print(f"public_tree: {out} is not empty", file=sys.stderr)
            return 2
        out.mkdir(parents=True, exist_ok=True)
        for src, rel in pairs:
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        found, n = scan_tree(out, pats)
        leaked = [p for p in NEVER if (out / p).exists()]
        found += [f"{p}: must not be in a public tree" for p in leaked]
        print(f"copied {len(files)} files to {out}")
    for line in found:
        print("privacy:", line)
    print(f"{n} text files scanned (zip contents included); {len(found)} finding(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
