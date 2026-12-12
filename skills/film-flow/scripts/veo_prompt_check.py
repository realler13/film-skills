#!/usr/bin/env python3
"""Check a Veo (Google Flow) image-to-video prompt against the film-flow prompt rules.

  python3 veo_prompt_check.py PROMPT.txt [PROMPT2.txt ...]
  python3 veo_prompt_check.py --text "A woman walks ..."
  python3 veo_prompt_check.py 09-takes/flow/prompts/H020.md         # a prompt file in the folder standard
  python3 veo_prompt_check.py --json BOOK.json --key veo.prompt      # every card of a shot data file
  echo "..." | python3 veo_prompt_check.py -

It reports, per prompt, the word count and findings at three levels:
  FAIL  breaks a rule that cost takes (length; the words teeth and young)
  WARN  probably wrong; read the reason and decide
  NOTE  something a complete prompt usually has
It reads words only. It cannot tell whether the first frame is right, whether the face is large enough, or
whether the action is physically possible in the time given: those are checks on the still and the take.

Options let a project move the limits: --min-words, --max-words, --allow WORD (may repeat) to silence one
finding (for example --allow lens for a close-up that already faces the camera in its first frame).
Words are counted as whitespace-separated tokens.
Exit status: 0 when no prompt has a FAIL, 1 otherwise, 2 for a usage error.
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

# word -> (level, reason). Matched as whole words, case-insensitive.
WORDS = {
    "teeth": ("FAIL", "naming teeth draws them; write 'her lips stay closed' and start from a closed-lip first frame"),
    "young": ("FAIL", "the word drifts a face younger; state an adult age once ('in her late twenties')"),
    "subtitle": ("WARN", "only allowed inside the closing line 'No text, captions or subtitles.'"),
    "logo": ("NOTE", "ask for 'no lettering or brand' and check every take for marks"),
}
INTERFACE = re.compile(r"\b(interface|UI|dialog box|notification|headline|ticker|menu)\b", re.I)
LOOK = re.compile(r"\b(lens|(looks?|glances?|turns?|flicks?|eyes?)\b[^.]{0,30}\b(to|at|into|toward|towards) the camera)\b", re.I)
NEVER_LOOK = re.compile(r"\b(never|not|without)\b[^.]{0,30}\b(lens|camera)\b", re.I)
SCREEN = re.compile(r"\b(screen|monitor|display|phone|panel|laptop|tablet|sign)\b", re.I)
PLAIN = re.compile(r"\b(plain|blank|no text|with nothing on it)\b", re.I)
TIMING = re.compile(r"\b(at|by|about|after|for the first|from the (very )?first)\b(?:[^.]|\.\d){0,40}\b(seconds?|moment)\b", re.I)
CAMERA = re.compile(r"\b(camera|locked[- ]off|tracks?|push(es)?|drifts?|glides?|arcs?|pans?|tilts?)\b", re.I)
MOVES = re.compile(r"\b(push(es)? in|pull(s)? back|pans?|tilts?|tracks?|arcs?|orbits?|cranes?|zooms?|dolly|dollies|glides?)\b", re.I)
SILENT = re.compile(r"does not speak or sing|lips stay closed", re.I)
QUOTED = re.compile(r"[\"“][^\"”]{2,}[\"”]")
NOTEXT = re.compile(r"no text, captions or subtitles", re.I)
PERSON = re.compile(r"\b(she|he|they|woman|man|person|her|his|their)\b", re.I)
MOOD = re.compile(r"\b(deadpan|smirk\w*|knowing|dry|menacing|cold|sultry|moody|dramatic|epic|intense)\b", re.I)


def words(text):
    return text.split()


def sentences_of(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def check(text, lo, hi, allow):
    out = []
    n = len(words(text))
    if n < lo or n > hi:
        out.append(("FAIL", f"{n} words; the rule is {lo} to {hi} in plain sentences"))
    low = text.lower()
    stripped = NOTEXT.sub("", text)
    for w, (level, why) in WORDS.items():
        if w in allow:
            continue
        hay = stripped if w == "subtitle" else text
        if re.search(rf"\b{w}\w*\b", hay, re.I):
            out.append((level, f"'{w}': {why}"))
    if "lens" not in allow:
        asks = [s for s in sentences_of(text) if LOOK.search(s) and not NEVER_LOOK.search(s)]
        if asks:
            out.append(("WARN", "asks for a look at the lens or camera: on a character who is not already facing "
                                "it in the first frame this turned the whole head and the turn broke identity "
                                "(four takes of four). Start face-on in the still, or write where the eyes stay "
                                "and 'she never looks into the lens': " + asks[0][:70]))
    if not NOTEXT.search(text):
        out.append(("WARN", "the closing line is missing: 'No text, captions or subtitles.'"))
    if SCREEN.search(text) and not PLAIN.search(text):
        out.append(("WARN", "a screen or sign is named but not said to stay plain; add 'the screen stays plain, "
                            "with no text or icons' (text and interface are drawn in code later)"))
    if INTERFACE.search(stripped) and "interface" not in allow:
        out.append(("WARN", "this may ask the model for readable text or an interface; a video model garbles "
                            "lettering, so draw it in code instead"))
    if PERSON.search(text) and not SILENT.search(text) and not QUOTED.search(text):
        out.append(("NOTE", "a person is named but the mouth is not settled: when a face is in frame add 'She "
                            "does not speak or sing; her lips stay closed.' (adapt the pronoun) or quote the exact "
                            "words; leave it out when only a hand is in frame (naming lips invites the face in)"))
    if QUOTED.search(text) and "sung" not in allow:
        out.append(("NOTE", "quoted words: Veo cannot hear the sound and sings slowly; keep this to one short "
                            "hook and send longer or faster lines to an audio-referenced model (film-seedance)"))
    if not TIMING.search(text) and "nothing" not in low:
        out.append(("NOTE", "no time is given for the action ('at about 2 seconds ...'); or say that nothing moves"))
    if not CAMERA.search(text):
        out.append(("NOTE", "the camera is not described; say 'locked-off camera' or give one move with a reason"))
    kinds = {m.group(0).lower().rstrip("s") for m in MOVES.finditer(text)}
    if len(kinds) > 1:
        out.append(("WARN", f"several camera moves ({', '.join(sorted(kinds))}); one dominant move per take"))
    moods = sorted({m.group(0).lower() for m in MOOD.finditer(text)})
    if len(moods) > 1:
        out.append(("WARN", f"mood words stack and are obeyed literally ({', '.join(moods)}); keep one, or "
                            "describe what the person does"))
    sentences = [s.lower() for s in sentences_of(text) if len(s.split()) > 3]
    dup = sorted({s for s in sentences if sentences.count(s) > 1})
    if dup:
        out.append(("WARN", "said twice (say each thing once): " + "; ".join(d[:60] for d in dup)))
    return n, out


def dig(obj, dotted):
    for part in dotted.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return None
        obj = obj[part]
    return obj if isinstance(obj, str) else None


def cards(node, key, trail=""):
    """Yield (label, prompt) for every dict under node that has the dotted key."""
    if isinstance(node, dict):
        text = dig(node, key)
        if text:
            yield (str(node.get("id", trail or "card")), text)
        for k, v in node.items():
            if k != key.split(".")[0]:
                yield from cards(v, key, f"{trail}.{k}" if trail else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from cards(v, key, f"{trail}[{i}]")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="prompt text files; '-' reads standard input")
    ap.add_argument("--text", help="check this string")
    ap.add_argument("--json", help="a shot data file; every object holding --key is checked")
    ap.add_argument("--key", default="veo.prompt", help="dotted key of the prompt inside a card (default veo.prompt)")
    ap.add_argument("--min-words", type=int, default=60)
    ap.add_argument("--max-words", type=int, default=140)
    ap.add_argument("--allow", action="append", default=[], metavar="WORD",
                    help="silence one finding: lens, teeth, young, subtitle, logo, interface, sung")
    ap.add_argument("--quiet", action="store_true", help="print only prompts with a FAIL or WARN")
    args = ap.parse_args()

    items = []
    if args.text:
        items.append(("--text", args.text))
    for f in args.files:
        items.append(("stdin", sys.stdin.read()) if f == "-" else (f, Path(f).read_text(encoding="utf-8")))
    if args.json:
        data = json.loads(Path(args.json).read_text(encoding="utf-8"))
        items.extend(cards(data, args.key))
    if not items:
        ap.print_usage(sys.stderr)
        return 2

    allow = {a.lower() for a in args.allow}
    failed = 0
    for label, text in items:
        n, found = check(text.strip(), args.min_words, args.max_words, allow)
        bad = any(level == "FAIL" for level, _ in found)
        failed += bad
        if args.quiet and not any(level in ("FAIL", "WARN") for level, _ in found):
            continue
        print(f"{label}: {n} words, {'FAIL' if bad else 'ok'}")
        for level, msg in found:
            print(f"  {level}  {msg}")
    print(f"{len(items)} prompt(s) checked, {failed} with a FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
