#!/usr/bin/env python3
"""Write the Remotion cut editor for an EDL: src/pieces/cut-editor/edits/<name>.tsx, Root.tsx, and media symlinks.

  python3 edl_to_remotion.py 11-cut/rough-v18.json            # -> edits/rough-v18.tsx, composition rough-v18
  python3 edl_to_remotion.py 11-cut/rough-v18.json --as rough-v18-b

Every EDL segment becomes one literal <Sequence key="seg-NNN" name="S070 own" from={..} durationInFrames={..}
trimBefore={..} playbackRate={..}> on one <Track> (one timeline row), so Remotion Studio's timeline can move and
trim it and save the numbers back into the .tsx. Remotion 4.0.545 timing (checked in node_modules/remotion
Sequence.js): durationInFrames and trimBefore count frames of the child clock, so
  from             = inFrame
  durationInFrames = (outFrame - inFrame) * speed
  trimBefore       = srcIn * fps
  playbackRate     = speed
The edit file is the director's once written: this tool refuses to replace an edit that differs from what it would write
(read it back first with remotion_to_edl.py, or write a new one with --as).

Media is never copied or moved: public/cut-editor/<repo folder> is a symlink to the repo folder (Remotion forwards
symlinks into its bundle). Root.tsx [gen] is rebuilt from every edits/*.tsx.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edl_roundtrip as er  # noqa: E402
from edl_roundtrip import is_black, load_edl, rel, replace_file, tiling_problems, add_root_arg, set_root  # noqa: E402

# Set by configure() from --piece and --public (relative to the project root). The composition's parts.tsx reads
# media from staticFile('cut-editor/...'), so --public must end in public/cut-editor unless parts.tsx is changed too.
PIECE = EDITS = PUBLIC = None


def configure(piece="src/pieces/cut-editor", public="public/cut-editor"):
    global PIECE, EDITS, PUBLIC
    PIECE = er.REPO / piece
    EDITS = PIECE / "edits"
    PUBLIC = er.REPO / public


def num(x):
    s = f"{float(x):.6f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def js_str(s):
    """A JSX attribute value: a plain "..." string, or {"..."} when it holds a quote or backslash (JSX attribute
    strings have no escapes; the v19-v26 edits broke Studio's bundle with \\" inside one)."""
    s = str(s)
    if '"' in s or "\\" in s:
        return "{" + json.dumps(s) + "}"
    return '"' + s + '"'


def component_name(name):
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z0-9]+", name) if p) or "Cut"


def link_media(paths):
    """Symlink each media file's folder (not the file) under public/cut-editor/. Remotion's render server answers
    404 for a symlinked file (serve-handler lstat), but serves a real file reached through a symlinked folder;
    its bundler forwards symlinks instead of copying, and Studio's asset scan does not descend into them."""
    for p in sorted(set(paths)):
        if not (er.REPO / p).exists():
            print("WARNING: missing media", p)
    dirs = sorted({str(Path(p).parent) for p in paths})
    dirs = [d for d in dirs if not any(d.startswith(o + "/") for o in dirs if o != d)]
    made = 0
    for d in dirs:
        target = (er.REPO / d).resolve()
        dst = PUBLIC / d
        if dst.is_symlink():
            if Path(os.readlink(dst)) == target:
                continue
        elif dst.is_dir():
            # an older layout linked single files here: those links (never media) give way to the folder link
            for f in dst.rglob("*"):
                if not f.is_symlink() and not f.is_dir():   # plain folders holding links are fine
                    sys.exit(f"{rel(dst)} holds a real file ({rel(f)}); not replacing it")
            for f in sorted(dst.rglob("*"), key=lambda q: -len(q.parts)):
                f.unlink() if f.is_symlink() else f.rmdir()
            dst.rmdir()
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(f".{dst.name}.tmp-{os.getpid()}")
        os.symlink(target, tmp)
        os.replace(tmp, dst)
        made += 1
    return made


def label_parts(x):
    """The fixed parts of a segment's label: take, supplier and line 2 (line 1's speed and frame range are drawn
    live in parts.tsx). The supplier is read from the source path (a folder named seedance, flow or veo); "label"
    on the segment, if present, is used as line 2 as it is."""
    src = x.get("raw") or x["source"]
    low = "/" + src.lower()
    sup = ("Seedance" if "/seedance/" in low else "Flow" if "/flow/" in low or "/veo/" in low
           else "archive" if "/04-archive/" in low else "code" if "/10-code/" in low else "take")
    take = Path(src).stem
    if x.get("label"):
        return take, sup, str(x["label"])
    l2 = ["lip sync ON" if x.get("role") == "sync" else "lip sync off"]
    if x.get("role") in ("flash", "code"):
        l2.append("code: " + Path(x["source"]).stem)
    elif x.get("raw"):
        l2.append("tracked: " + Path(x["source"]).stem)
    if x.get("role") == "cover" and x.get("note"):
        l2.append(x["note"].split(";")[0][:60])
    return take, sup, " · ".join(l2)


def build_edit(edl, edl_path, name):
    fps = edl["fps"]
    comp = component_name(name)
    lines = [
        f"// Generated by edl_to_remotion.py from {rel(edl_path)}; from then on this file is the director's edit.",
        f"// base-edl: {rel(edl_path)}",
        f"// composition: id={name} fps={fps} width={edl['width']} height={edl['height']} "
        f"frames={edl['masterFrames']} component={comp}",
        f"// Read it back: python3 remotion_to_edl.py src/pieces/cut-editor/edits/{name}.tsx",
        "// Each <Sequence> is one EDL segment (key = its number in the base EDL). Studio's timeline may change",
        "// from, durationInFrames and trimBefore; durationInFrames and trimBefore count child-clock frames",
        "// (visible frames x playbackRate; trimBefore / fps = srcIn seconds).",
        "// showLabels (Studio props panel) only draws the label boxes; it never changes timing.",
        "import React from 'react';",
        "import {AbsoluteFill, Sequence, Track} from 'remotion';",
        "import {Black, Clip, CutProps, LabelsContext, Master} from '../parts';",
        "",
        f"export const {comp}: React.FC<CutProps> = ({{showLabels}}) => (",
        "  <LabelsContext.Provider value={showLabels}>",
        "  <AbsoluteFill style={{backgroundColor: 'black'}}>",
        '    <Track name="picture">',
    ]
    for i, s in enumerate(edl["segments"], 1):
        frames = s["outFrame"] - s["inFrame"]
        speed = float(s.get("speed") or 1)
        attrs = (f'key="seg-{i:03d}" name={js_str(s["shot"] + " " + s["role"])} from={{{s["inFrame"]}}} '
                 f'durationInFrames={{{num(frames * speed)}}} trimBefore={{{num(float(s.get("srcIn") or 0) * fps)}}} '
                 f'playbackRate={{{num(speed)}}}')
        if is_black(s):
            child = f'<Black shot={js_str(s["shot"])} role={js_str(s["role"])} />'
        else:
            take, sup, line2 = label_parts(s)
            child = (f'<Clip src={js_str(s["source"])} shot={js_str(s["shot"])} role={js_str(s["role"])} '
                     f'take={js_str(take)} supplier={js_str(sup)} line2={js_str(line2)} />')
        lines += [f"      <Sequence {attrs}>", f"        {child}", "      </Sequence>"]
    lines += [
        "    </Track>",
        f"    <Master src={js_str(edl['audio'])} />",
        "  </AbsoluteFill>",
        "  </LabelsContext.Provider>",
        ");",
        "",
    ]
    return "\n".join(lines)


def props_literals(text):
    """{composition id: the literal text of its defaultProps={...}} in a Root.tsx (brace-matched), so whatever
    Studio's props panel saved there is kept verbatim when Root.tsx is rebuilt."""
    out = {}
    for m in re.finditer(r'<Composition\s+id="([^"]+)"', text):
        i = text.find("defaultProps={", m.end())
        nxt = text.find("<Composition", m.end())
        if i < 0 or (0 <= nxt < i):
            continue
        j, depth = i + len("defaultProps="), 0
        for k in range(j, len(text)):
            depth += {"{": 1, "}": -1}.get(text[k], 0)
            if depth == 0:
                out[m.group(1)] = text[j + 1:k]
                break
    return out


def build_root(initial=None):
    """Root.tsx from the headers of edits/*.tsx. A header may name its own schema (schema=NAME, exported by the
    edit file); otherwise cutSchema. defaultProps: what Root.tsx already holds for that id (Studio's saves),
    else initial[id], else {showLabels: false}."""
    entries = []
    for f in sorted(EDITS.glob("*.tsx")):
        head = f.read_text(encoding="utf-8").split("\n", 4)
        m = next((re.match(r"// composition: (.*)", h) for h in head if h.startswith("// composition:")), None)
        if not m:
            continue
        kv = dict(x.split("=", 1) for x in m.group(1).split())
        entries.append((f.stem, kv))
    old = (PIECE / "Root.tsx").read_text(encoding="utf-8") if (PIECE / "Root.tsx").exists() else ""
    saved = props_literals(old)
    initial = initial or {}
    out = ["// Generated by edl_to_remotion.py from the headers of edits/*.tsx; only Studio's props-panel save",
           "// writes here by hand (each composition's defaultProps), and the generator keeps those values.",
           "import React from 'react';", "import {Composition} from 'remotion';",
           "import {cutSchema} from './parts';"]
    for stem, kv in entries:
        names = kv["component"] + (", " + kv["schema"] if "schema" in kv else "")
        out.append(f"import {{{names}}} from './edits/{stem}';")
    out += ["", "export const RemotionRoot: React.FC = () => (", "  <>"]
    for stem, kv in entries:
        props = saved.get(kv["id"]) or initial.get(kv["id"]) or "{showLabels: false}"
        out += [f'    <Composition', f'      id="{kv["id"]}"', f'      component={{{kv["component"]}}}',
                f'      durationInFrames={{{kv["frames"]}}}', f'      fps={{{kv["fps"]}}}',
                f'      width={{{kv["width"]}}}', f'      height={{{kv["height"]}}}',
                f'      schema={{{kv.get("schema", "cutSchema")}}}',
                f'      defaultProps={{{props}}}', '    />']
    out += ["  </>", ");", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl", help="EDL JSON, e.g. 11-cut/rough-v18.json")
    ap.add_argument("--as", dest="name", help="edit name (default: the EDL's file stem)")
    ap.add_argument("--piece", default="src/pieces/cut-editor", help="the Remotion piece folder, holding parts.tsx "
                    "and index.ts (templates/cut-editor/ of film-conform), relative to the root")
    ap.add_argument("--public", default="public/cut-editor", help="where the media folder links go, relative to "
                    "the root (parts.tsx reads staticFile('cut-editor/...'))")
    add_root_arg(ap)
    args = ap.parse_args()
    set_root(args.root)
    configure(args.piece, args.public)
    edl_path = Path(args.edl).resolve()
    edl = load_edl(edl_path)
    name = args.name or edl_path.stem
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        sys.exit(f"edit name must be lower-case kebab (a Remotion composition id): {name}")
    probs = tiling_problems(edl["segments"], edl["masterFrames"])
    if probs:
        sys.exit(f"the EDL does not tile 0..{edl['masterFrames']}: {probs[:5]}")

    EDITS.mkdir(parents=True, exist_ok=True)
    target = EDITS / f"{name}.tsx"
    text = build_edit(edl, edl_path, name)
    if target.exists():
        if target.read_text(encoding="utf-8") != text:
            sys.exit(f"{rel(target)} exists and differs (the director's edit?). Read it back with remotion_to_edl.py, "
                     f"or write another edit with --as {name}-b")
        print("unchanged", rel(target))
    else:
        replace_file(target, text)
        print("wrote", rel(target), f"({len(edl['segments'])} segments)")
    replace_file(PIECE / "Root.tsx", build_root())
    media = [s["source"] for s in edl["segments"] if not is_black(s)] + [edl["audio"]]
    n = link_media(media)
    print(f"media: {len(set(media))} files through folder links under public/cut-editor/ ({n} new)")
    print("open it: npx remotion studio   (composition", name + ")")


if __name__ == "__main__":
    main()
