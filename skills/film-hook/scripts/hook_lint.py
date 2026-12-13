#!/usr/bin/env python3
"""Hook lint: read a Suno request (style, exclude list, lyric) for the choices that measured flat, before any
credit is spent. It points to lines to rethink; it does not judge a song. Only the ear does that.

  python3 hook_lint.py --request 01-song/tasks/suno-brief-r04.md --title "Stay here"
  python3 hook_lint.py --style style.txt --exclude exclude.txt --lyrics lyric.md --title "Stay here"
  python3 hook_lint.py --request a.md --request b.md --title "..." --json      # several directions side by side

--request reads a Markdown file and takes the first fenced block after a heading or bold line that names the
style, the exclude list and the lyric ("## Style", "**Suno style**", "## Exclude styles", "**Lyric**"). Each field
must be in its own fenced block: a style written as a plain paragraph is not
found, and a field that is not found is reported as a WARN (missing-field). Use --style, --exclude and --lyrics
for files laid out another way.
Run from the film root; paths are as given. Standard library only. Writes nothing.

Checks (FAIL exits 1; WARN is printed, and fails too with --strict):
  style-length      FAIL  the style is over --max-style (1000) characters: the cap the 4 Dec 2026 panel was given;
                          Suno's own field limit is not recorded, check it in the form
  missing-field     WARN  --request found no exclude list or lyric block (no style: style-length WARN)
  flat-words        WARN  the style or a section tag asks for flatness: deadpan, flat, monotone, dry, talk-sung,
                          spoken, murmured, clipped, whisper, one note, two-note, three-note, chant (the words in
                          the 4 Dec 2026 requests whose takes measured flat); a negated one ("never whispers") is
                          flagged too, because the word is still in the prompt
  answer-banned     WARN  the exclude list bans what answers a hook: backing vocals or singers, choir, crowd, gang
                          shouts, chant, second singer, call and response, harmonies, melismatic runs
  no-answer         WARN  no line in parentheses inside a chorus or hook section (nothing answers the title)
  late-title        WARN  more than --max-words-before (20) sung words before the first title
  title-count       WARN  the title is sung fewer than --min-title (6) times
  quoted-lyric      WARN  the style quotes words that are also in the lyric ("hold NOW", "sing QUAN-tum")
  syllable-notes    WARN  the style spells out syllables or stresses in capitals (QUAN-tum, POST)
  long-tag          WARN  a bracketed section tag of more than --max-tag-words (10) words; long tags risk being sung
  artist-ref        WARN  "in the style of", "sounds like", "a la" in the style (no artist names in a style)
Also printed: characters in the style, words sung, lines sung and the share of distinct lines (repetition).
"""
import argparse, json, re, sys

FLAT = [r"dead\s*pan", r"\bflat\b", r"monoton\w*", r"\bdry\b", r"talk[- ]sung", r"talk[- ]sing\w*", r"\bspoken\b",
        r"murmur\w*", r"\bclipped\b", r"whisper\w*", r"\bone (?:low )?note\b", r"\btwo[- ]note\b",
        r"\bthree[- ]note\b", r"\bchant\w*"]
ANSWERS = [r"backing (?:vocals?|singers?)", r"\bchoir\b", r"\bcrowd\b", r"gang (?:shouts?|vocals?)", r"\bchant\b",
           r"second (?:singer|voice)", r"call[- ]and[- ]response", r"\bharmon(?:y|ies)\b", r"melismatic"]
ARTIST = [r"in the style of", r"sounds? like", r"\ba la\b", r"\bà la\b"]


def blocks_from_request(path):
    text = open(path, encoding="utf-8").read()
    out, want, fence, buf = {}, None, False, []
    for line in text.splitlines():
        if fence:
            if line.strip().startswith("```"):
                if want and want not in out:
                    out[want] = "\n".join(buf).strip()
                fence, want, buf = False, None, []
            else:
                buf.append(line)
            continue
        if line.strip().startswith("```"):
            fence, buf = True, []
            continue
        m = re.match(r"\s*(?:#+\s*|\*\*)(.*)", line)
        if m and (line.lstrip().startswith("#") or line.lstrip().startswith("**")):
            h = m.group(1).lower()
            if re.match(r"\s*#\s", line):
                want = None   # the document title (# ...) never arms a slot
            elif "exclude" in h:
                want = "exclude"
            elif "lyric" in h:
                want = "lyrics"
            elif "style" in h:
                want = "style"
            else:
                want = None   # an unrelated heading ends the search (a title must not arm the lyric slot)
    return out


def sections(lyric):
    """[(tag, [lines])] in order; lines before any tag go under ''."""
    out, tag = [("", [])], ""
    for raw in lyric.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.fullmatch(r"\[(.*)\]", line)
        if m:
            out.append((m.group(1), []))
        else:
            out[-1][1].append(line)
    return [s for s in out if s[0] or s[1]]


def norm(s):
    return re.sub(r"[^a-z0-9' ]+", " ", s.lower()).split()


def lint(style, exclude, lyric, a):
    res = {"checks": [], "stats": {}}

    def add(level, check, msg):
        res["checks"].append({"level": level, "check": check, "message": msg})

    style, exclude, lyric = style or "", exclude or "", lyric or ""
    secs = sections(lyric)
    tags = [t for t, _ in secs if t]
    sung = [(t, l) for t, ls in secs for l in ls]
    res["stats"] = {"style_chars": len(style), "words_sung": sum(len(norm(l)) for _, l in sung),
                    "lines_sung": len(sung),
                    "distinct_line_share": round(len({" ".join(norm(l)) for _, l in sung}) / max(1, len(sung)), 2)}
    if not style:
        add("WARN", "style-length", "no style text found")
    elif len(style) > a.max_style:
        add("FAIL", "style-length", f"style is {len(style)} characters, over the cap of {a.max_style}")
    for where, text in [("style", style)] + [(f"tag [{t}]", t) for t in tags]:
        for p in FLAT:
            for m in re.finditer(p, text, re.I):
                neg = re.search(r"\b(?:not|never|no|without)\b[^.;,]{0,25}$", text[:m.start()], re.I)
                add("WARN", "flat-words", f"{where}: '{m.group(0)}' " + (
                    "is negated, but the word is still in the prompt: put it in the exclude list" if neg
                    else "asks for flatness"))
    for p in ANSWERS:
        for m in re.finditer(p, exclude, re.I):
            add("WARN", "answer-banned", f"exclude list bans '{m.group(0)}', which could answer the hook")
    hook_secs = [(t, ls) for t, ls in secs if re.search(r"(?<!pre-)(?<!pre )\b(?:chorus|hook)\b", t, re.I)]
    if lyric and hook_secs and not any(re.match(r"\(.*\)", l) or re.search(r"\(.+\)", l) for _, ls in hook_secs for l in ls):
        add("WARN", "no-answer", "no line in parentheses inside a chorus or hook: nothing answers the title")
    if lyric and not hook_secs:
        add("WARN", "no-answer", "no section tagged chorus or hook")
    if a.title and lyric:
        title = norm(a.title)
        words_seen, before, count = 0, None, 0
        for _, line in sung:
            words = norm(line)
            pos = 0
            while pos < len(words):
                if title and words[pos:pos + len(title)] == title:
                    if before is None:
                        before = words_seen + pos
                    count += 1
                    pos += len(title)
                else:
                    pos += 1
            words_seen += len(words)
        res["stats"].update({"title_count": count, "words_before_title": before})
        if before is None:
            add("WARN", "late-title", f"the title '{a.title}' is never sung as written")
        elif before > a.max_words_before:
            add("WARN", "late-title", f"{before} words are sung before the first title (more than {a.max_words_before})")
        if count < a.min_title:
            add("WARN", "title-count", f"the title is sung {count} times (fewer than {a.min_title})")
    lyric_words = {w for _, l in sung for w in norm(l) if len(w) > 2}
    for m in re.finditer(r"[\"“]([^\"”]{1,60})[\"”]", style):
        if set(norm(m.group(1))) & lyric_words:
            add("WARN", "quoted-lyric", f"style quotes lyric words: \"{m.group(1)}\"")
    for m in re.finditer(r"\b[A-Z]{3,}(?:-[a-z]+)?\b", style):
        if m.group(0) not in {"BPM", "TR", "EDM", "DNB", "UK", "USA", "AI", "R&B", "SID", "CRT", "MIDI"}:
            add("WARN", "syllable-notes", f"style spells out '{m.group(0)}' in capitals")
    for t in tags:
        if len(t.split()) > a.max_tag_words:
            add("WARN", "long-tag", f"[{t}] has {len(t.split())} words (more than {a.max_tag_words})")
    for p in ARTIST:
        for m in re.finditer(p, style, re.I):
            add("WARN", "artist-ref", f"style has '{m.group(0)}': name a genre and a sound, never an artist")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--request", action="append", default=[], help="a Markdown request or direction; repeatable")
    ap.add_argument("--style", help="a text file holding the style field")
    ap.add_argument("--exclude", help="a text file holding the exclude list")
    ap.add_argument("--lyrics", help="a text file holding the lyric with bracketed section tags")
    ap.add_argument("--title", help="the hook line as sung (the title), for the position and count checks")
    ap.add_argument("--max-style", type=int, default=1000, help="style cap in characters (1000)")
    ap.add_argument("--max-words-before", type=int, default=20)
    ap.add_argument("--min-title", type=int, default=6)
    ap.add_argument("--max-tag-words", type=int, default=10)
    ap.add_argument("--strict", action="store_true", help="WARN fails too")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    jobs = []
    for r in a.request:
        b = blocks_from_request(r)
        jobs.append((r, b.get("style"), b.get("exclude"), b.get("lyrics")))
    if a.style or a.exclude or a.lyrics:
        rd = lambda p: open(p, encoding="utf-8").read() if p else None
        jobs.append(("files", rd(a.style), rd(a.exclude), rd(a.lyrics)))
    if not jobs:
        ap.error("give --request or at least one of --style, --exclude, --lyrics")
    results, bad = [], 0
    for name, s, e, l in jobs:
        r = lint(s, e, l, a)
        r["source"] = name
        if name != "files":
            for field, val in (("exclude list", e), ("lyric", l)):   # a missing style is reported by style-length
                if not val:
                    r["checks"].insert(0, {"level": "WARN", "check": "missing-field",
                                           "message": f"no {field} found in a fenced block under its heading"})
        results.append(r)
        bad += any(c["level"] == "FAIL" or (a.strict and c["level"] == "WARN") for c in r["checks"])
    if a.json:
        print(json.dumps(results, indent=1, ensure_ascii=False))
    else:
        for r in results:
            st = r["stats"]
            print(f"== {r['source']}")
            print("   " + ", ".join(f"{k} {v}" for k, v in st.items()))
            for c in r["checks"]:
                print(f"   {c['level']:<4} {c['check']:<15} {c['message']}")
            if not r["checks"]:
                print("   no findings")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
