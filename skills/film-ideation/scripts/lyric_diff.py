#!/usr/bin/env python3
"""Compare the words a song candidate sings with the lyrics that were sent: dropped, added, changed.

  python3 lyric_diff.py 01-song/SONG.md HEARD [--json OUT.json] [--strict]
  python3 lyric_diff.py 02-treatment/words/lyrics-v03.md 01-song/auditions/r1-take1-heard.txt

SONG.md    the lyric sheet (film-project's folder standard: 01-song/SONG.md, or the draft sent,
           02-treatment/words/lyrics-vNN.md). If the file has a "## Lyrics" heading, the first fenced block after it is
           read; otherwise the whole file. Lines in [brackets] (section tags) and # lines are skipped.
HEARD      what the candidate actually sings, from any transcript tool:
           - a .txt file of words (line breaks do not matter);
           - film-takes' word_times.py output (its "heard" list, else the words of its "lines");
           - any JSON list of strings or of objects with a "word" or "text" field
             (for example a song service's own aligned lyrics, if it returns them).

The report goes line by line through the sheet: each line's words with what was dropped (-word),
added (+word) or sung differently (sheet -> heard). The last line is the summary for the listening
page: "N/M sheet words heard, D dropped, A added, C changed".

Read it as a pointer to where to listen, not as a verdict. A recogniser mishears sung words, misses
words in another language entirely (a Japanese line under an English model shows as dropped), and
hears backing vocals as additions. Mark unconfirmed differences as listening checks on the page.

--strict   exit 1 when anything differs (for scripted checks). Default: exit 0 and report.
Standard library only.
"""
import argparse, difflib, json, os, re, sys


def norm(w):
    w = w.lower().replace('’', "'")
    return re.sub(r"[^\w']", '', w, flags=re.UNICODE).replace('_', '').strip("'")


def sheet_lines(path):
    txt = open(path, encoding='utf-8').read()
    m = re.search(r'^##\s+Lyrics\s*$', txt, re.M)
    if m:
        f = re.search(r'```[^\n]*\n(.*?)```', txt[m.end():], re.S)
        if f:
            txt = f.group(1)
    out = []
    for raw in txt.splitlines():
        s = raw.strip()
        if not s or s.startswith('#') or (s.startswith('[') and s.endswith(']')) or s.startswith('```'):
            continue
        s = re.sub(r'\[[^\]]*\]', ' ', s)
        words = [w for w in (norm(x) for x in s.split()) if w]
        if words:
            out.append((s, words))
    return out


def heard_words(path):
    txt = open(path, encoding='utf-8').read()
    if not path.lower().endswith('.json'):
        return [w for w in (norm(x) for x in txt.split()) if w]
    d = json.loads(txt)
    items = []
    if isinstance(d, dict) and isinstance(d.get('heard'), list):   # word_times.py: what the recogniser heard,
        items = [h[2] if isinstance(h, list) else h for h in d['heard']]   # even when that is nothing
    elif isinstance(d, dict) and d.get('lines'):
        for L in d['lines']:   # 'w' is the lyric word: it counts as heard only when it was timed on the stem
            items += [w.get('w') or w.get('text') or w.get('word') or '' for w in L.get('words', [])
                      if 'onset' not in w or w.get('onset') is not None]
    elif isinstance(d, list):
        for x in d:
            items.append(x if isinstance(x, str) else (x.get('word') or x.get('text') or ''))
    else:
        sys.exit('HEARD JSON: expected word_times output or a list of words')
    words = []
    for it in items:
        words += [w for w in (norm(x) for x in str(it).split()) if w]
    return words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('sheet', help='the lyric sheet: 01-song/SONG.md or 02-treatment/words/lyrics-vNN.md')
    ap.add_argument('heard', help='what the candidate sings: a transcript, word_times.py output or aligned lyrics')
    ap.add_argument('--json', help='also write the per-line result as JSON, inside the layout (for example 01-song/auditions/r1-take1-diff.json); new file, then renamed')
    ap.add_argument('--strict', action='store_true', help='exit 1 when anything differs')
    a = ap.parse_args()
    for p in (a.sheet, a.heard):
        if not os.path.isfile(p):
            sys.exit(f'not a file: {p}')
    lines = sheet_lines(a.sheet)
    sheet = [(li, w) for li, (_, ws) in enumerate(lines) for w in ws]
    if not sheet:
        sys.exit('no lyric words found in the supplied sheet')
    heard = heard_words(a.heard)
    sm = difflib.SequenceMatcher(None, [w for _, w in sheet], heard, autojunk=False)
    per = [{'line': i + 1, 'text': t, 'dropped': [], 'added': [], 'changed': []} for i, (t, _) in enumerate(lines)]
    ok = dropped = added = changed = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            ok += i2 - i1
        elif tag == 'delete':
            for k in range(i1, i2):
                per[sheet[k][0]]['dropped'].append(sheet[k][1]); dropped += 1
        elif tag == 'insert':
            at = sheet[min(i1, len(sheet) - 1)][0] if sheet else 0
            per[at]['added'] += heard[j1:j2]; added += j2 - j1
        else:
            a_ws = [sheet[k][1] for k in range(i1, i2)]
            per[sheet[i1][0]]['changed'].append(f"{' '.join(a_ws)} -> {' '.join(heard[j1:j2])}"); changed += 1
    flagged = 0
    for p in per:
        marks = [f'-{w}' for w in p['dropped']] + [f'+{w}' for w in p['added']] + p['changed']
        if marks:
            flagged += 1
            print(f"line {p['line']:>3}  {p['text']}\n          {'  '.join(marks)}")
    total = len(sheet)
    print(f"{ok}/{total} sheet words heard, {dropped} dropped, {added} added, {changed} changed; "
          f"{flagged} of {len(per)} lines to check by ear")
    if a.json:
        tmp = a.json + '.part'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump({'sheet': os.path.basename(a.sheet), 'heard': os.path.basename(a.heard),
                       'matched': ok, 'sheetWords': total, 'dropped': dropped, 'added': added,
                       'changed': changed, 'lines': per}, fh, indent=1, ensure_ascii=False)
        os.replace(tmp, a.json)
    if a.strict and (dropped or added or changed):
        sys.exit(1)


if __name__ == '__main__':
    main()
