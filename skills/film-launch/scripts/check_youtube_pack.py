#!/usr/bin/env python3
"""check_youtube_pack: check a video platform pack before anyone pastes it.

  python3 check_youtube_pack.py PACK [--vtt FILE.vtt] [--film-seconds S] [--urls FILE] [--require TEXT ...]
                                     [--require-file FILE] [--forbid WORD ...] [--hashtags 5] [--titles 3]
                                     [--older-film] [--short]

PACK is a folder holding TITLE.txt, DESCRIPTION.txt and optionally TAGS.txt (see ../templates/); in the project
layout it is 13-final/launch/youtube/, the caption file 13-final/master/out/<slug>.en.vtt, the URLs
04-archive/sources.csv and the required wording 13-final/launch/wording.txt.

Checks (YouTube fields checked 12 Dec 2026; pass --title-limit, --description-limit, --tags-limit to change them):
  titles      TITLE.txt has --titles options written "1. Title"; each is under the title limit (100) and none
              starts with "Slop Tape" (the character series or the film's name alone; director, 13 Dec 2026).
  length      DESCRIPTION.txt is at most the description limit (5,000) and contains no angle bracket.
  hashtags    the last line is exactly --hashtags words, each starting with #.
  chapters    lines "m:ss Text": at least three, the first 00:00, in order, each at least 10 s. With
              --film-seconds the last chapter is measured to the film's end.
  captions    with --vtt: every chapter after the first is the text of a caption cue that starts in that second
              (a trailing note in brackets and a final full stop are ignored; [bracketed] cues are skipped).
  sources     with --urls (a text file, one URL per line, or a CSV with a "url" column): every URL is in the
              description.
  wording     the standalone film skills credit (not with --older-film), every --require text, and every non-empty line of --require-file, appears word for word.
  forbidden   no --forbid word appears (case-insensitive) in the titles, description or tags: a placeholder such
              as [LINK], an outdated model name, a private person's name.
  tags        TAGS.txt, when present, is at most 500 including separators and quotes for multiword tags.
  pinned      PINNED-COMMENT.txt (every long film; director, 12 Dec 2026: "yes, premiere and pinned comment for all"):
              --pinned-min to --pinned-max characters (600 to 1,000), a "Before this one:" line followed by links,
              only the words to post (no "pin", no instructions, no angle-bracket placeholders). Not with --short.

Prints one line per failure and a summary. Exit 0 when every check passes, 1 otherwise, 2 on a usage error.
Reads only; writes nothing. Standard library.
"""
import argparse, csv, pathlib, re, sys


CREDIT = "Made with our open film skills: https://github.com/realler13/film-skills"


def tag_count(text):
    tags = [tag.strip() for tag in text.split(",") if tag.strip()]
    return max(0, len(tags) - 1) + sum(len(t) + (2 if " " in t else 0) for t in tags)


def clock(m):
    parts = [int(x) for x in m.split(":")]
    return parts[0] * 60 + parts[1] if len(parts) == 2 else parts[0] * 3600 + parts[1] * 60 + parts[2]


def vtt_cues(path):
    out = []
    for block in re.split(r"\n\s*\n", pathlib.Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")):
        m = re.search(r"(?:(\d+):)?(\d+):(\d+\.\d+)\s+-->.*\n([\s\S]+)", block)
        if m:
            text = " ".join(m.group(4).split())
            if not text.startswith("["):
                out.append((int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), text))
    return out


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r" \([^)]*\)$", "", s)).strip().rstrip(".").lower()


def urls_from(path):
    p = pathlib.Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".csv":
        rows = list(csv.DictReader(text.splitlines()))
        key = next((k for k in (rows[0].keys() if rows else []) if k and k.strip().lower() == "url"), None)
        if key is None:
            sys.exit(f"check_youtube_pack: {path} has no 'url' column")
        return [r[key].strip() for r in rows if r.get(key, "").strip()]
    return [l.strip() for l in text.splitlines() if l.strip().startswith("http")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack", help="the pack folder, normally 13-final/launch/youtube")
    ap.add_argument("--vtt", help="the caption file uploaded with the film, 13-final/master/out/<slug>.en.vtt")
    ap.add_argument("--film-seconds", type=float)
    ap.add_argument("--urls", help="URLs one per line, or a CSV with a url column, such as 04-archive/sources.csv")
    ap.add_argument("--require", action="append", default=[])
    ap.add_argument("--require-file", help="lines that must appear word for word, such as 13-final/launch/wording.txt")
    ap.add_argument("--forbid", action="append", default=[])
    ap.add_argument("--older-film", action="store_true",
                    help="a film released before 12 Dec 2026: its description keeps its posted wording, no skills credit")
    ap.add_argument("--hashtags", type=int, default=5)
    ap.add_argument("--titles", type=int, default=3)
    ap.add_argument("--title-limit", type=int, default=100)
    ap.add_argument("--description-limit", type=int, default=5000)
    ap.add_argument("--tags-limit", type=int, default=500)
    ap.add_argument("--min-chapter", type=float, default=10.0)
    ap.add_argument("--pinned-min", type=int, default=600)
    ap.add_argument("--pinned-max", type=int, default=1000)
    ap.add_argument("--short", action="store_true", help="a Short: no Premiere and no pinned comment")
    a = ap.parse_args()
    pack = pathlib.Path(a.pack)
    if not (pack / "TITLE.txt").is_file() or not (pack / "DESCRIPTION.txt").is_file():
        print(f"check_youtube_pack: {pack} needs TITLE.txt and DESCRIPTION.txt", file=sys.stderr)
        return 2
    fails = []
    need = lambda ok, msg: fails.append(msg) if not ok else None

    title_text = (pack / "TITLE.txt").read_text(encoding="utf-8")
    titles = [m.group(1).strip() for m in re.finditer(r"^\d+\. (.+)$", title_text, re.M)]
    need(len(titles) == a.titles, f"titles: {len(titles)} option(s) found, {a.titles} wanted")
    for t in titles:
        need(t and not re.search(r"[<>]", t), "titles: empty or contains an angle bracket")
        need(not re.match(r"\s*slop\s*tape\b", t, re.I),
             f"titles: names the channel, not a series (director, 13 Dec 2026): {t}")
        need(len(t) < a.title_limit, f"titles: {len(t)} characters (limit under {a.title_limit}): {t}")

    desc = (pack / "DESCRIPTION.txt").read_text(encoding="utf-8").rstrip("\n")
    need(len(desc) <= a.description_limit, f"length: the description is {len(desc):,} characters (limit {a.description_limit:,})")
    need("<" not in desc and ">" not in desc, "length: the description contains an angle bracket (refused by the platform; or a template field was left in)")
    if not a.older_film:   # films released before 12 Dec 2026 keep the wording they were posted with
        need(CREDIT in desc.splitlines(), "wording: missing standalone film skills credit")
    last = desc.splitlines()[-1].split() if desc else []
    need(len(last) == a.hashtags and all(w.startswith("#") and len(w) > 1 for w in last),
         f"hashtags: the last line must be exactly {a.hashtags} hashtags; found: {' '.join(last)[:80]!r}")

    ch = [(clock(m.group(1)), m.group(2).strip()) for m in re.finditer(r"^((?:\d+:)?\d+:\d\d) (.+)$", desc, re.M)]
    need(len(ch) >= 3, f"chapters: {len(ch)} found, at least 3 wanted")
    if ch:
        need(ch[0][0] == 0 and re.search(r"^00:00 ", desc, re.M), "chapters: start at 00:00")
        need(all(b[0] > x[0] for x, b in zip(ch, ch[1:])), "chapters: not in ascending order")
        ends = [c[0] for c in ch[1:]] + ([a.film_seconds] if a.film_seconds else [])
        for (t, name), e in zip(ch, ends):
            need(e - t >= a.min_chapter, f"chapters: {t // 60}:{t % 60:02d} {name!r} lasts {e - t:.1f} s (minimum {a.min_chapter:g})")
    if a.vtt and ch:
        cues = vtt_cues(a.vtt)
        for i, (t, name) in enumerate(ch):
            if i == 0:
                continue
            hit = any(norm(text) == norm(name) and t <= s < t + 1 for s, text in cues)
            need(hit, f"captions: chapter {t // 60}:{t % 60:02d} {name!r}: no caption cue with that text starts in that second")

    if a.urls:
        for u in urls_from(a.urls):
            need(u in desc, f"sources: missing from the description: {u}")
    wording = list(a.require)
    if a.require_file:
        wording += [l.strip() for l in pathlib.Path(a.require_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    for w in wording:
        need(w in desc, f"wording: missing word for word: {w[:90]}")

    tags = (pack / "TAGS.txt").read_text(encoding="utf-8").strip() if (pack / "TAGS.txt").is_file() else ""
    if tags:
        need(tag_count(tags) <= a.tags_limit, f"tags: {tag_count(tags)} characters (limit {a.tags_limit})")
    everything = "\n".join([title_text, desc, tags]).lower()
    for w in a.forbid:
        need(w.lower() not in everything, f"forbidden: {w!r} appears")

    pinned = pack / "PINNED-COMMENT.txt"
    if not a.short:
        if not pinned.is_file():
            fails.append("pinned: no PINNED-COMMENT.txt (every long film has one)")
        else:
            pc = pinned.read_text(encoding="utf-8").strip()
            need(a.pinned_min <= len(pc) <= a.pinned_max,
                 f"pinned: {len(pc)} characters (wanted {a.pinned_min} to {a.pinned_max})")
            after = pc.split("Before this one:", 1)
            need(len(after) == 2 and re.search(r"https?://", after[1]),
                 'pinned: needs a "Before this one:" line followed by links to the earlier films')
            need(not re.search(r"\bpin(ned|ning)?\b|\bpost this\b|⋮|[<>]", pc, re.I),
                 "pinned: only the words to post (no pin instructions, no <placeholders>)")
            for w in a.forbid:
                need(w.lower() not in pc.lower(), f"forbidden: {w!r} appears in the pinned comment")

    for f in fails:
        print("FAIL", f)
    print(f"{pack}: titles {[len(t) for t in titles]}, description {len(desc):,}/{a.description_limit:,}, "
          f"{len(ch)} chapters, tags {tag_count(tags)}/{a.tags_limit}; {len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
