#!/usr/bin/env python3
"""check_codex_prompt.py: check a Codex hand-off file before the director pastes it.

Usage:
  check_codex_prompt.py PROMPT.md [PROMPT.md ...] [--kind stills|build|note] [--forbid WORD ...]

Reads the one fenced block in each file (the text Codex pastes) and checks:
  - the file has exactly one fenced block (the paste block);
  - the block's first line starts with "Work inside the project layout (AGENTS.md)" (the folder
    standard of film-project, references/layout.md; every Codex prompt starts with it);
  - the block contains a director's-decisions block ("DIRECTOR'S DECISIONS" or "Director's decisions"),
    with at least one numbered item after it, and a line saying the decisions override the reports
    (warning only when the override line is missing);
  - for --kind stills (the default): the line "runs on the director's subscription, no cost limit"
    or "run on the subscription: no cost limit";
  - no dollar figure and no "stop at $N" style cap anywhere in the block;
  - no "git add -A" / "git add ." unless the word "never" precedes it on the same line;
  - no word given with --forbid; a home-folder path is a warning (a prompt kept inside a private
    project may name the project folder; a prompt quoted in anything that leaves the project may not);
  - no unfilled {{placeholders}} left from the template;
  - for --kind stills, a block that uses blockouts (a guide render or a -blockout.md file) states the camera
    approval state: a "camera approval" section or the camera gate pass (warning only).
--kind note skips the decisions check (a short note for a round already running).
--kind build skips the subscription line (a coded build carries no stills).

Exit status: 0 when every file passes (warnings allowed), 1 on any failure, 2 on bad usage.
Standard library only.
"""
import argparse
import re
import sys

FENCE = re.compile(r"^```[^\n]*\n(.*?)^```\s*$", re.S | re.M)
DECISIONS = re.compile(r"director'?s decisions", re.I)
OVERRIDE = re.compile(r"override", re.I)
SUBSCRIPTION = re.compile(
    r"(runs?|run) on (the director's )?(the )?subscription[:,]? (no cost limit)", re.I)
DOLLAR = re.compile(r"(\$\s?\d|\d\s?(usd|dollars?)\b|\bstop (and ask )?(at|if)[^\n]*\$)", re.I)
GIT_ADD_ALL = re.compile(r"git add (-A|--all|\.)(\s|$)")
PRIVATE = re.compile(r"(/home/[^\s/]+|/Users/[^\s/]+|~/[A-Za-z])")
LAYOUT_LINE = "Work inside the project layout (AGENTS.md)"
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
NUMBERED = re.compile(r"^\s*1[.)]\s+\S", re.M)
BLOCKOUT = re.compile(r"guide render|-blockout\.md|blockouts/out/", re.I)
CAMERA_STATE = re.compile(r"camera approval|camera gate|before-frames|check_cameras", re.I)


def check(path, kind, forbid):
    fails, warns = [], []
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        return [f"cannot read: {e}"], warns
    blocks = FENCE.findall(text)
    if len(blocks) != 1:
        fails.append(f"expected exactly one fenced paste block, found {len(blocks)}")
        if not blocks:
            return fails, warns
    block = blocks[0]

    first = next((ln.strip() for ln in block.splitlines() if ln.strip()), "")
    if not first.startswith(LAYOUT_LINE):
        fails.append(f"the paste block does not start with '{LAYOUT_LINE}'")

    if kind != "note":
        m = DECISIONS.search(block)
        if not m:
            fails.append("no director's-decisions block in the paste block")
        else:
            tail = block[m.end():]
            if not NUMBERED.search(tail):
                fails.append("director's-decisions block has no numbered decision after it")
            if not OVERRIDE.search(block[max(0, m.start() - 200):m.end() + 300]):
                warns.append("decisions block does not say it overrides the reports where they differ")
            if len(block) - m.start() > len(block) * 0.6:
                warns.append("decisions block is not near the end of the prompt (film 7 put it early; "
                             "the template puts it last)")
    if kind == "stills" and not SUBSCRIPTION.search(block):
        fails.append("missing the line 'runs on the director's subscription, no cost limit'")
    if kind == "stills" and BLOCKOUT.search(block) and not CAMERA_STATE.search(block):
        warns.append("the block uses blockouts but does not state the camera approval state "
                     "(a CAMERA APPROVAL section with the check_gates.py --before-frames pass)")

    for n, line in enumerate(block.splitlines(), 1):
        if DOLLAR.search(line):
            fails.append(f"block line {n}: dollar figure or cap: {line.strip()[:80]}")
        g = GIT_ADD_ALL.search(line)
        if g and "never" not in line[:g.start()].lower():
            fails.append(f"block line {n}: asks for '{g.group(0).strip()}'")
    for n, line in enumerate(text.splitlines(), 1):
        if PRIVATE.search(line):
            warns.append(f"line {n}: home-folder path: {PRIVATE.search(line).group(0)}")
        for w in forbid:
            if w.lower() in line.lower():
                fails.append(f"line {n}: forbidden word '{w}'")
        if PLACEHOLDER.search(line) and not line.lstrip().startswith(("<!--", "#")):
            fails.append(f"line {n}: unfilled placeholder {PLACEHOLDER.search(line).group(0)}")
    return fails, warns


def main():
    ap = argparse.ArgumentParser(
        description="Check a Codex hand-off file (one paste block that starts with the layout line, "
                    "decisions block, subscription line, no dollar caps, no private paths).",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("files", nargs="+", metavar="PROMPT.md")
    ap.add_argument("--kind", choices=["stills", "build", "note"], default="stills",
                    help="stills (default): sheet and still rounds; build: a coded build; "
                         "note: a short note for a running round")
    ap.add_argument("--forbid", action="append", default=[], metavar="WORD",
                    help="a private word that must not appear (repeatable)")
    a = ap.parse_args()
    bad = 0
    for f in a.files:
        fails, warns = check(f, a.kind, a.forbid)
        for w in warns:
            print(f"{f}: warning: {w}")
        for x in fails:
            print(f"{f}: FAIL: {x}")
        if fails:
            bad += 1
        else:
            print(f"{f}: ok")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
