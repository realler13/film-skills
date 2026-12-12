#!/usr/bin/env python3
"""Check the entries of 05-research/RESEARCH.md: every claim sourced, dated and quoted; every reference tested
for its audience; every real video tested for relevance and use. Exit 1 on any failure.

  python3 check_research.py 05-research/RESEARCH.md [--max-age 30] [--fail-stale] [--today 2026-11-30]

RESEARCH.md may hold any prose. The checker reads only entries: a level-3 heading followed by
"- key: value" lines, one of which is "- kind:". The shape (references/research.md has the full text):

  ### C01 · Short name of the fact
  - kind: claim                      claim | reference | video
  - status: kept                     kept (default) | dropped
  - used in: pre-chorus line 1; shot S010 phone headline
  - source: https://primary.example/page   (a Markdown link is fine)
  - checked: 2026-11-29
  - quote: "the source's own words that carry the fact"
  - verdict: verified                verified | partly | unverified | false

  ### R01 · A film, meme, song or scene the gag leans on
  - kind: reference
  - used in: ...
  - source: where the reference itself can be seen or read
  - whose reference: the lead's / the director's / the writer's, and why it fits the lead's world
  - audience: yes | partly | no, then who will get it and what is lost by those who do not
  - relevance: what it gives the film that nothing else would

  ### V01 · A real video quoted, cited, shown on a screen or cut in
  - kind: video
  - used in: ...
  - source: https://... (the original upload or publisher, not a re-upload)
  - checked: 2026-11-29
  - on topic: yes, ...       - recognisable: yes, ...       - period-right: yes, ...
  - usable: yes, its own real footage, attributed
  - licence: ...             - credit: as it will be written

A dropped entry needs only "- reason:" besides kind and status; it stays in the file so the same
idea is not researched twice.

Fails on: a missing or empty field; a placeholder (TODO, TBD, <...> other than a <https://...>
autolink, {{...}}); a source that is not
an http(s) URL (claims and videos); a date that is not YYYY-MM-DD or lies in the future; a kept claim
whose verdict is not verified or partly; a kept video with any test answered "no"; a kept reference
whose audience answer is "no" without "- keep because:"; a duplicate id.
Warns on: no dropped entries at all (a research pass that dropped nothing has usually not looked
hard), and with --max-age N, entries checked more than N days ago (--fail-stale makes those fail).
Standard library only.
"""
import argparse, datetime as dt, re, sys

REQUIRED = {
    'claim': ['used in', 'source', 'checked', 'quote', 'verdict'],
    'reference': ['used in', 'source', 'whose reference', 'audience', 'relevance'],
    'video': ['used in', 'source', 'checked', 'on topic', 'recognisable', 'period-right', 'usable', 'licence', 'credit'],
}
URL_KINDS = {'claim', 'video'}
VIDEO_TESTS = ['on topic', 'recognisable', 'period-right', 'usable']
PLACEHOLDER = re.compile(r'\bTODO\b|\bTBD\b|<(?!https?://)[^>\n]+>|\{\{', re.I)
HEAD = re.compile(r'^###\s+(\S+)\s*(?:[·:\-]\s*(.*))?$')
FIELD = re.compile(r'^\s*[-*]\s+([a-z][a-z \-]*?)\s*:\s*(.*)$')
ALIASES = {'recognizable': 'recognisable', 'license': 'licence', 'period right': 'period-right', 'used': 'used in'}


def parse(text):
    entries, cur = [], None
    for n, line in enumerate(text.splitlines(), 1):
        h = HEAD.match(line)
        if h or line.startswith('#'):
            if cur and 'kind' in cur['f']:
                entries.append(cur)
            cur = {'id': h.group(1), 'title': (h.group(2) or '').strip(), 'line': n, 'f': {}} if h else None
            continue
        if cur is not None:
            m = FIELD.match(line)
            if m:
                k = ALIASES.get(m.group(1).strip(), m.group(1).strip())
                cur['f'][k] = m.group(2).strip()
            elif line.strip() and cur['f'] and line.startswith(('  ', '\t')):
                last = list(cur['f'])[-1]
                cur['f'][last] += ' ' + line.strip()
    if cur and 'kind' in cur['f']:
        entries.append(cur)
    return entries


def url_of(v):
    m = re.search(r'https?://[^)\s]+', v)
    return m.group(0) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('research', help='the project\'s research file, 05-research/RESEARCH.md')
    ap.add_argument('--max-age', type=int, help='list entries checked more than N days ago')
    ap.add_argument('--fail-stale', action='store_true', help='with --max-age, stale entries fail')
    ap.add_argument('--today', help='YYYY-MM-DD to use as today (default: the system date)')
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    entries = parse(open(a.research, encoding='utf-8').read())
    fails, warns, seen = [], [], {}
    counts = {}
    for e in entries:
        f, where = e['f'], f"{e['id']} (line {e['line']})"
        kind = f.get('kind', '').lower().split()[0] if f.get('kind') else ''
        status = (f.get('status') or 'kept').lower().split()[0]
        counts[(kind, status)] = counts.get((kind, status), 0) + 1
        if e['id'] in seen:
            fails.append(f"{where}: duplicate id (first at line {seen[e['id']]})")
        seen.setdefault(e['id'], e['line'])
        if kind not in REQUIRED:
            fails.append(f"{where}: kind '{f.get('kind')}' is not claim, reference or video"); continue
        if status not in ('kept', 'dropped'):
            fails.append(f"{where}: status '{status}' is not kept or dropped"); continue
        if status == 'dropped':
            if not f.get('reason'):
                fails.append(f"{where}: dropped with no reason")
            continue
        for k in REQUIRED[kind]:
            v = f.get(k, '')
            if not v:
                fails.append(f"{where}: no '{k}'")
            elif PLACEHOLDER.search(v):
                fails.append(f"{where}: '{k}' is still a placeholder")
        if kind in URL_KINDS and f.get('source') and not url_of(f['source']):
            fails.append(f"{where}: source is not an http(s) URL")
        if 'checked' in REQUIRED[kind] and f.get('checked'):
            m = re.match(r'(\d{4}-\d{2}-\d{2})', f['checked'])
            try:
                d = dt.date.fromisoformat(m.group(1)) if m else None
            except ValueError:
                d = None
            if not d:
                fails.append(f"{where}: checked '{f['checked']}' is not YYYY-MM-DD")
            elif d > today:
                fails.append(f"{where}: checked {d} is in the future")
            elif a.max_age is not None and (today - d).days > a.max_age:
                (fails if a.fail_stale else warns).append(f"{where}: checked {d}, {(today - d).days} days ago; check again")
        if kind == 'claim':
            v = f.get('verdict', '').lower()
            if v and not v.startswith(('verified', 'partly')):
                fails.append(f"{where}: kept with verdict '{f['verdict']}'; unverified stays out of the film")
        if kind == 'video':
            for k in VIDEO_TESTS:
                if f.get(k, '').lower().startswith('no'):
                    fails.append(f"{where}: kept but '{k}' is no")
        if kind == 'reference' and f.get('audience', '').lower().startswith('no') and not f.get('keep because'):
            fails.append(f"{where}: the audience will not recognise it; drop it or add '- keep because:'")
    if not entries:
        fails.append('no entries found: each needs a "### ID · title" heading and a "- kind:" line')
    if entries and not any(s == 'dropped' for (_, s) in counts):
        warns.append('no dropped entries: list what was considered and cut, with the reason')
    for w in warns:
        print('warning:', w)
    for x in fails:
        print('FAIL:', x)
    summary = ', '.join(f"{n} {k} {s}" for (k, s), n in sorted(counts.items()))
    print(f"{len(entries)} entries ({summary or 'none'}); {len(fails)} failures, {len(warns)} warnings")
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
