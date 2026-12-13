#!/usr/bin/env python3
"""Check one reviewed handoff block per file for any receiving agent.

The block opens with the layout line. A build or stills brief includes numbered
director decisions. An amendment (--kind note) can refer back to the main brief.
For stills, name the director as the person generating images in Google Flow
and tell the agent not to generate images. Keep spend out of every brief.
Warn when a camera guide lacks approval context, decisions appear too early,
the override is missing or a private path appears. Review the meaning by hand.

Exit 0 on success (warnings allowed), 1 for a failed check, 2 for bad arguments.
"""
import argparse
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^```[^\n]*\n(.*?)^```\s*$", re.S | re.M)
DECISIONS = re.compile(r"director['’]?s decisions", re.I)
OVERRIDE = re.compile(r"override", re.I)
LEGACY = re.compile(r"no cost limit|unlimited (?:images|spend)|runs? on (?:the director['’]s )?(?:the )?subscription", re.I)
FLOW = re.compile(r"\bdirector\b.{0,70}\b(?:generates?|makes?|runs?|creates?)\b.{0,70}\b(?:google )?flow\b", re.I)
NO_IMAGES = re.compile(r"\b(?:do not|never|don['’]t|must not) (?:generate|make|create)(?: or (?:edit|make|create))? (?:any )?(?:images|stills|sheets)\b|\bno image generation\b", re.I)
DOLLAR = re.compile(r"(\$\s?\d|\d\s?(usd|dollars?)\b|\bstop (and ask )?(at|if)[^\n]*\$)", re.I)
GIT_ADD_ALL = re.compile(r"\bgit\s+add\s+(?:-A|--all|\.)(?=\s|$|[.,;`)])")
PRIVATE = re.compile(r"(/(?:home|Users)/[^\s/]+|~/[A-Za-z])")
LAYOUT_LINE = "Work inside the project layout (AGENTS.md)"
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
NUMBERED = re.compile(r"^\s*1[.)]\s+\S", re.M)
BLOCKOUT = re.compile(r"guide render|-blockout\.md|blockouts/out/", re.I)
CAMERA_STATE = re.compile(r"camera approval|camera gate|before-frames|check_cameras", re.I)


def check(path, kind, forbid):
    fails, warns = [], []
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeError):
        return ["cannot read file as UTF-8"], warns
    blocks = FENCE.findall(text)
    if len(blocks) != 1:
        fails.append(f"expected exactly one fenced paste block, found {len(blocks)}")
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
            if m.start() < len(block) * 0.4:
                warns.append("move the decisions block near the end")
    compact = " ".join(block.split())
    if LEGACY.search(compact):
        fails.append("obsolete subscription or unlimited spending instruction")
    if kind == "stills" and not (FLOW.search(compact) and NO_IMAGES.search(compact)):
        fails.append("state that the director generates images in Google Flow and tell the agent not to generate images")
    if kind == "stills" and BLOCKOUT.search(block) and not CAMERA_STATE.search(block):
        warns.append("the block uses blockouts but does not state the camera approval state "
                     "(a CAMERA APPROVAL section with the film-project/scripts/check_gates.py --before-frames pass)")

    for n, line in enumerate(block.splitlines(), 1):
        money = line
        if kind == "build":   # a shell positional parameter ("$1", ${2}) in a build command is not a price
            money = re.sub(r"\$\{?\d\}?(?=[\"'`}\s/]|$)", "", line)
        if DOLLAR.search(money):
            fails.append(f"block line {n}: dollar figure or cap")
        for g in GIT_ADD_ALL.finditer(line):   # every occurrence: "never git add -A; then git add ." still asks
            if not re.search(r"(?:never|do not|don['’]t)\s+(?:run\s+|use\s+)?`?$", line[:g.start()], re.I):
                fails.append(f"block line {n}: asks for '{g.group(0).strip()}'")
    for n, line in enumerate(text.splitlines(), 1):
        if PRIVATE.search(line):
            warns.append(f"line {n}: private path")
        for w in forbid:
            if w.lower() in line.lower():
                fails.append(f"line {n}: forbidden word")
        if PLACEHOLDER.search(line):
            fails.append(f"line {n}: unfilled placeholder")
    return fails, warns


def main():
    ap = argparse.ArgumentParser(
        description="Check a build, Flow card or review handoff, or a short amendment.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("files", nargs="+", metavar="PROMPT.md")
    ap.add_argument("--kind", choices=["stills", "build", "note"], default="stills",
                    help="stills (default): Flow cards or download review; build: a coded build; "
                         "note: a short note for a running round")
    ap.add_argument("--forbid", action="append", default=[], metavar="WORD",
                    help="a private word that must not appear (repeatable)")
    a = ap.parse_args()
    bad = 0
    for path in a.files:
        fails, warns = check(path, a.kind, a.forbid)
        f = Path(path).name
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
