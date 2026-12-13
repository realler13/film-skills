#!/usr/bin/env python3
"""build_publish_page: one local release page for one film or project, from its publish.json.

  python3 build_publish_page.py 13-final/launch/publish.json [--out 13-final/pages/publish.html] [--check] [--strict]
      [--upload-txt 13-final/launch/youtube/UPLOAD.txt] [--social DIR]

See references/schema.md for sources, calendar precedence, live counts, social links and ticks.
Reads local data only. A generated page contains private paths. Keep it local.

Exit 1 (and nothing written) when: the JSON is not valid or has no film.title; a file named is missing and not
marked "coming"; a text file referenced is missing; an item names a calendar row that does not exist; a social folder given (--social or socialDir) does not
exist; with --strict,
also on any warning (a placeholder left in a text, a text over its limit, a date that differs from the calendar).
--check writes nothing. --upload-txt also writes the upload settings as plain text (for an UPLOAD.txt the
film-launch pack keeps). Posts nothing, plays nothing. Requires the local film-books pagekit.
"""
import argparse, datetime as dt, html, json, os, re, sys, unicodedata
sys.dont_write_bytecode = True   # leave no __pycache__ in the skills
from pathlib import Path

# Use the same page components in the repository or a standalone installation.
_kit = Path(__file__).resolve().parents[2] / "film-books" / "scripts"
if (_kit / "pagekit.py").is_file():
    sys.path.insert(0, str(_kit))
try:
    import pagekit as kit
except ImportError as exc:
    raise SystemExit("Set PYTHONPATH to the film-books scripts directory or installed pagekit folder.") from exc


def E(x):
    return html.escape(str(x))
STATUSES = {"draft": "Draft", "scheduled": "Scheduled", "published": "Published", "in production": "In production"}
SOCIAL, SOCIAL_ROOT, SOCIAL_STATE = {}, None, "not configured"  # set by load_social(); nothing is read at import
_INO = {}


def load_social(d):
    """The social folder (given by --social or publish.json's socialDir; there is no default). Its social-map.json maps an
    original path to its hard link in the folder (written by that folder's own builder). Returns an error string or None."""
    global SOCIAL, SOCIAL_ROOT, SOCIAL_STATE
    SOCIAL, SOCIAL_ROOT = {}, None
    _INO.clear()
    if d is None:
        SOCIAL_STATE = "not configured"
        return None
    d = Path(d)
    if not d.is_dir():
        SOCIAL_STATE = "not found"
        return f"socialDir not found: {d}"
    SOCIAL_ROOT = str(d).rstrip("/") + "/"
    m = d / "social-map.json"
    if not m.is_file():
        SOCIAL_STATE = "no social-map.json in it"
        return None
    try:
        SOCIAL = json.loads(m.read_text(encoding="utf-8"))
        SOCIAL_STATE = "ok"
    except ValueError as e:
        SOCIAL_STATE = "social-map.json unreadable"
        return f"{m}: {e}"
    return None


def social_of(p):
    """The hard link in the social folder for a file: by its exact path, else by inode (a path that is another name of the same file)."""
    if p is None or not SOCIAL:
        return None
    s = SOCIAL.get(str(p))
    if s:
        return s
    if not _INO:
        for o, d in SOCIAL.items():
            try:
                st = os.stat(o)
                _INO.setdefault((st.st_dev, st.st_ino), d)
            except OSError:
                pass
    try:
        st = os.stat(p)
    except OSError:
        return None
    return _INO.get((st.st_dev, st.st_ino))


def tilde(p):
    """A path for display: the home folder written as ~."""
    p, h = str(p), str(Path.home())
    return "~" + p[len(h):] if p == h or p.startswith(h + "/") else p


def rel_lines(full):
    """Two lines: the folder (relative to the social folder, lighter) and the file name (bold)."""
    full = str(full)
    rel = full[len(SOCIAL_ROOT):] if SOCIAL_ROOT and full.startswith(SOCIAL_ROOT) else tilde(full)
    dr, _, nm = rel.rpartition("/")
    return f"<div class=rp><div class=rd>{E(dr + '/' if dr else '')}</div><div><b>{E(nm)}</b></div></div>"


def path_ui(p, label="copy full path", cls="sm", inline_btn=True):
    """The path block of a file: two lines relative to the social folder (folder lighter, file bold) and one button that copies the full
    absolute path. The original repo path sits in a small collapsed 'source' detail. A file with no social link shows its own path (under ~)."""
    s = social_of(p)
    full = s or str(p)
    btn = f"<button class={cls} data-copy='{E(full)}'>{E(label)}</button>"
    line = rel_lines(full)
    if s:
        line += (f"<details class=src><summary>source</summary><code>{E(str(p))}</code> <button class={cls} data-copy='{E(str(p))}'>copy full path</button></details>")
    return btn, line


TZ = ["PT"]   # film.release.tz, set when the data loads


def when_str(d, t="", sched=False, yt=False):
    """'Mon 30 Nov · 09:00 PT'; no time: 'scheduled on YouTube' (a YouTube row he scheduled) or 'any time'."""
    if not d:
        return "no date"
    try:
        x = dt.date.fromisoformat(d)
    except ValueError:
        return d
    ds = f"{x.strftime('%a')} {x.day} {x.strftime('%b')}" + (f" {x.year}" if x.year != dt.date.today().year else "")
    if t:
        return f"{ds} · {t} {TZ[0]}"
    return f"{ds} · " + ("scheduled on YouTube" if (sched and yt) else "any time")


# Platform limits checked 12 Dec 2026. See references/schema.md for counting conventions.
SKILLS_CREDIT = "Made with our open film skills: https://github.com/realler13/film-skills"


def taglen(text):
    tags = [t.strip() for t in text.split(",") if t.strip()]
    return max(0, len(tags) - 1) + sum(len(t) + 2 * (" " in t) for t in tags)


LIMITS = {"x": 280, "title": 100, "description": 5000, "tags": 500, "linkedin": 3000, "short-title": 100}
URL_RE = r"https?://\S+|\[[^\]\n]{0,40}link\]"
URL = re.compile(URL_RE)
PLACEHOLDER = re.compile(r"\[[^\]\n]*(?:link|to write|TBD|TODO|coming|placeholder)[^\]\n]*\]", re.I)


def xlen(t):
    """X's weighted count: a link (or a [... link] placeholder) is 23; wide characters count 2."""
    t = URL.sub("x" * 23, unicodedata.normalize("NFC", t or ""))
    return sum(1 if (c <= 4351 or 8192 <= c <= 8205 or 8208 <= c <= 8223 or 8242 <= c <= 8247) else 2 for c in map(ord, t))


class Page:
    def __init__(self, src, out, social=None):
        self.src, self.root, self.out = src, src.parent, out
        self.err, self.warn, self.diffs, self.placeholders = [], [], [], {}
        self.makes = set()
        self.data = self.load(src)
        TZ[0] = ((self.data.get("film") or {}).get("release") or {}).get("tz") or "PT"
        # the social folder: --social (already resolved) wins over publish.json's socialDir (relative to this file); no default
        sd = social if social is not None else (self.path(self.data["socialDir"]) if self.data.get("socialDir") else None)
        e = load_social(sd)
        if e:
            self.err.append(e)
        self.cal_rows, self.cal_shorts, self.cal_public, self.cal = {}, {}, [], {}
        self.weeks = []  # (iso year, iso week, [(row id, date, label)]) with more than one film release
        self.load_calendar()
        self.release_weeks()
        self.ledger, self.ledger_state = self.load_ledger()

    # ---------- loading ----------
    def load(self, path):
        try:
            d = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(f"{path}: {e}")
        for inc in d.get("include", []):
            p = self.path(inc)
            if not p.is_file():
                self.err.append(f"include not found: {inc}")
                continue
            extra = json.loads(p.read_text(encoding="utf-8"))
            for k, v in extra.items():
                d.setdefault(k, v)
        if not (d.get("film") or {}).get("title"):
            sys.exit(f"{path}: film.title is required")
        # Drop failed candidates before resolving media or building the optional text export.
        if kit.failed(d.get("player")):
            d.pop("player")
        upload = d.get("upload") or {}
        for owner, key in ((d, "shorts"), (d, "files"), (upload, "thumbnails"), (d, "decisions")):
            if key in owner:
                owner[key] = [row for row in owner[key] if not kit.failed(row)]
        return d

    def path(self, p):
        if not p:
            return None
        p = Path(os.path.expanduser(str(p)))
        return p if p.is_absolute() else (self.root / p).resolve()

    def rel(self, p):
        return os.path.relpath(p, self.out.parent)

    def text(self, v, where=""):
        if v is None:
            return ""
        if isinstance(v, dict) and "file" in v:
            p = self.path(v["file"])
            if not p.is_file():
                self.err.append(f"{where}: text file not found: {v['file']}")
                return ""
            return p.read_text(encoding="utf-8").rstrip("\n")
        if isinstance(v, list):
            return "\n".join(map(str, v))
        return str(v)

    def load_calendar(self):
        c = self.data.get("calendar") or {}
        self.cal = c
        if c.get("posts"):
            p = self.path(c["posts"])
            if p.is_file():
                cj = json.loads(p.read_text(encoding="utf-8"))
                self.cal_rows = {r["id"]: r for r in cj.get("posts", [])}
                for x in cj.get("posted", []):  # posted natively already: a row of its own, posted
                    self.cal_rows.setdefault(x["id"], dict(id=x["id"], date=x.get("date"), time="", channel="x", film=x.get("film"),
                                                           kind="posted on his X", title=x.get("note", ""), posted=True))
            else:
                self.warn.append(f"calendar not found: {c['posts']} (dates are the page's own)")
        if c.get("shorts"):
            p = self.path(c["shorts"])
            if p.is_file():
                sj = json.loads(p.read_text(encoding="utf-8"))
                self.cal_shorts = {s["key"]: s for s in sj.get("shorts", [])}
                self.cal_public = sj.get("public", [])
            else:
                self.warn.append(f"Shorts calendar not found: {c['shorts']}")

    def release_weeks(self):
        """One release a week: every film release row of the whole calendar (a row with "release": true, or whose kind
        starts with one of calendar.releaseKinds, default "film upload"), grouped by ISO week. Read only; a week with
        two or more releases is a warning."""
        kinds = tuple(k.lower() for k in (self.cal.get("releaseKinds") or ["film upload"]))
        own = (self.data["film"].get("release") or {}).get("calendar")
        by = {}
        for r in self.cal_rows.values():
            if not r.get("date") or r.get("channel") == "task":
                continue
            if r.get("release") is True or r["id"] == own or str(r.get("kind", "")).lower().startswith(kinds):
                try:
                    y, w, _ = dt.date.fromisoformat(r["date"]).isocalendar()
                except ValueError:
                    continue
                by.setdefault((y, w), []).append((r["id"], r["date"], r.get("title") or r.get("kind") or ""))
        self.weeks = [(y, w, sorted(v, key=lambda x: x[1])) for (y, w), v in sorted(by.items()) if len(v) > 1]
        for y, w, v in self.weeks:
            self.warn.append(f"one release a week: {len(v)} film releases in ISO week {y}-W{w:02d}: "
                             + ", ".join(f"{i} {d}" for i, d, _ in v))

    def load_ledger(self):
        """The Buffer ledger (read only): buffer.ledger in publish.json, else <social folder>/buffer/buffer-ledger.json.
        Its rows are keyed by calendar row id, each with status draft / scheduled / missing, dueAt and checkedAt."""
        b = self.data.get("buffer") or {}
        p = self.path(b["ledger"]) if b.get("ledger") else (Path(SOCIAL_ROOT) / "buffer" / "buffer-ledger.json" if SOCIAL_ROOT else None)
        if p is None:
            return {}, "not configured"
        if not p.is_file():
            if b.get("ledger"):
                self.warn.append(f"Buffer ledger not found: {b['ledger']}")
            return {}, "not found"
        try:
            return (json.loads(p.read_text(encoding="utf-8")).get("rows") or {}), "ok"
        except (ValueError, AttributeError) as e:
            self.warn.append(f"Buffer ledger unreadable: {e}")
            return {}, "unreadable"

    def film_rows(self):
        c = self.cal
        films = c.get("film") or []
        films = [films] if isinstance(films, str) else films
        ids, pre = set(c.get("ids", [])), tuple(c.get("idPrefixes", []))
        out = []
        for r in self.cal_rows.values():
            if (r.get("film") in films or any(str(r.get("shortKey", "")).startswith(f + "-") for f in films)
                    or r["id"] in ids or (pre and r["id"].startswith(pre))):
                out.append(r)
        for k, s in self.cal_shorts.items():
            if s.get("film") in films and "yts-" + k not in self.cal_rows:
                out.append(dict(id="yts-" + k, date=s.get("date"), time="", channel="youtube",
                                kind=f"Short · {'scheduled on YouTube (by him)' if s.get('scheduled') else s.get('status', '')}",
                                title=s.get("title"), source="shorts", scheduled=bool(s.get("scheduled")), posted=bool(s.get("posted"))))
        return sorted(out, key=lambda r: (r.get("date") or "", r.get("time") or ""))

    # ---------- dates ----------
    def resolve(self, label, date, time, calid):
        """The calendar's date wins. Returns (date, time, flag html)."""
        if not calid:
            return date, time, ""
        row = self.cal_rows.get(calid)
        if row is None and calid.startswith("yts-") and calid[4:] in self.cal_shorts:
            s = self.cal_shorts[calid[4:]]
            row = {"date": s.get("date"), "time": ""}
        if row is None:
            self.err.append(f"{label}: calendar row {calid} not found")
            return date, time, f"<span class='flag bad'>not in the calendar: {E(calid)}</span>"
        cd, ct = row.get("date"), row.get("time") or time
        if date and cd and date != cd:
            self.diffs.append((label, date, cd))
            return cd, ct, f"<span class=flag title='the calendar is authoritative'>calendar date; this page said {E(fmt_date(date))}</span>"
        return cd or date, ct, CAL_OK

    def short_dates(self, s):
        key = s.get("key")
        y = s.get("youtube") or {}
        x = s.get("x") or {}
        yid = y.get("calendar") or (("yts-" + key) if key and (("yts-" + key) in self.cal_rows or key in self.cal_shorts) else None)
        xid = x.get("calendar")
        if not xid and key:
            xid = next((r["id"] for r in self.cal_rows.values() if r.get("shortKey") == key and r.get("channel") == "x"), None)
        yd = self.resolve(f"Short {key} YouTube", y.get("date") or s.get("date"), "", yid)
        xd = self.resolve(f"Short {key} X", x.get("date"), x.get("time"), xid)
        return yd, xd, (self.cal_rows.get(xid) if xid else None)

    # ---------- ticks ----------
    def flags(self, rid, item=None, public=False):
        """(scheduled, posted) for an item: its own fields, else the calendar row's, else the Shorts calendar's."""
        item = item or {}
        row = self.cal_rows.get(rid) if rid else None
        if row is None and rid and rid.startswith("yts-") and rid[4:] in self.cal_shorts:
            s = self.cal_shorts[rid[4:]]
            row = {"scheduled": s.get("scheduled"), "posted": bool(s.get("posted"))}
        row = row or {}
        sc = item.get("scheduled", row.get("scheduled"))
        po = item.get("posted", row.get("posted")) or public
        return bool(sc), bool(po)

    def tickbar(self, rid, sc, po, label=""):
        if not rid:
            return ""
        i = E(rid)
        box = lambda kind, on: f"<label><input type=checkbox class=tkb data-kind={kind} data-row='{i}'{' checked' if on else ''}> {kind}</label>"
        st = "posted" if po else ("scheduled" if sc else "to do")
        cls = {"posted": "s-posted", "scheduled": "s-scheduled", "to do": "s-todo"}[st]
        return (f"<span class=tk>{E(label)}{box('scheduled', sc)}{box('posted', po)}<span class='st {cls}' data-row='{i}'>{st}</span></span>")

    # ---------- small html ----------
    def file_line(self, f, where):
        if isinstance(f, str):
            f = {"path": f}
        p = self.path(f.get("path"))
        ok = p is not None and p.exists()
        coming = str(f.get("expected", "")).lower() in ("coming", "to make", "planned")
        if not ok and not coming:
            self.err.append(f"{where}: missing {f.get('path')}")
        size = human(p.stat().st_size) if ok and p.is_file() else ""
        state = ("" if ok else f"<span class='chip {'warn' if coming else 'bad'}'>{'coming' if coming else 'missing'}</span>")
        link = f"<a href='{E(self.rel(p))}'>{E(p.name)}</a>" if ok else f"<span>{E(p.name if p else '?')}</span>"
        bits = " · ".join(b for b in (size, f.get("specs", "")) if b)
        note = f"<div class=mut>{E(f['note'])}</div>" if f.get("note") else ""
        btn, sline = path_ui(p) if ok else ("", "")
        return (f"<div class=file><div class=fl><b>{E(f.get('label', ''))}</b> {link} {state}"
                f"{f'<div class=mut>{E(bits)}</div>' if bits else ''}{note}{sline}</div>"
                f"{btn}</div>")

    def copy(self, label, text, kind="chars", limit=None, where=""):
        if (kind == "description" and not self.data.get("older_film")
                and SKILLS_CREDIT not in (text or "").splitlines()):   # older films keep their posted wording
            self.warn.append(f"{where or label}: missing the film skills credit line")
        if not text:
            return ""
        if kind in {"title", "short-title", "description"} and re.search("[<>]", text):
            self.warn.append(f"{where or label}: remove angle brackets")
        limit = limit or LIMITS.get(kind)
        n = {"x": xlen, "tags": taglen}.get(kind, len)(text)
        at_title_limit = kind in {"title", "short-title"} and n == limit
        over = bool(limit) and n > limit
        if over:
            self.warn.append(f"{where or label}: {n} > {limit}")
        if at_title_limit:
            self.warn.append(f"{where or label}: studio titles must be under {limit} characters")
        ph = PLACEHOLDER.findall(text)
        for x in set(ph):
            self.placeholders[x] = self.placeholders.get(x, 0) + 1
        mode = kind if kind in {"x", "tags", "title", "short-title"} else "chars"
        rows = min(18, max(1, text.count("\n") + 1 + len(text) // 110))
        return (f"<div class=blk><div class=bh><span class=lab>{E(label)}</span>"
                + "".join(f"<span class='chip warn'>{E(p)}</span>" for p in sorted(set(ph)))
                + f"<span class='n{' bad' if over or at_title_limit else ''}' data-mode={mode} data-limit='{limit or ''}'>{n:,}{('/' + format(limit, ',')) if limit else ''}</span>"
                f"<button class=sm data-copyblk>Copy</button></div><textarea rows={rows} spellcheck=false>{E(text)}</textarea></div>")

    def images(self, paths, where):
        o = []
        for p in paths or []:
            q = self.path(p)
            if not q.exists():
                self.err.append(f"{where}: missing image {p}")
                o.append(f"<div class=imgph>missing: {E(str(p))}</div>")
            else:
                o.append(f"<a href='{E(self.rel(q))}'><img loading=lazy src='{E(self.rel(q))}' alt=''></a>")
        return f"<div class=imgs>{''.join(o)}</div>" if o else ""

    def post(self, p, kind="x", group="", film_thread=False):
        """An X thread, a LinkedIn post or another post: date from the calendar, texts with counts."""
        label = p.get("label") or p.get("title") or p.get("id") or group
        row = self.cal_rows.get(p.get("calendar")) if p.get("calendar") else None
        text = self.text(p.get("text"), label)
        replies = [self.text(r, label) for r in p.get("replies", [])]
        if not text and row:  # the text lives in the calendar only
            text, replies = row.get("text", ""), replies or list(row.get("replies", []) or [])
        d, t, flag = self.resolve(label, p.get("date"), p.get("time"), p.get("calendar"))
        ch = p.get("channel") or kind
        ck = "x" if ch == "x" else ("linkedin" if ch == "linkedin" else "chars")
        mode = p.get("mode")
        o = [f"<article class=card><div class=whenbig>{E(when_str(d, t, bool(p.get('calendar')) and self.flags(p['calendar'], p)[0], ch == 'youtube'))}</div><div class=ch><span class='chip ch-{E(ch)}'>{E(CHANNELS.get(ch, ch))}</span>"
             + (f"<span class='chip mode'>{E(mode)}</span>" if mode else "")
             + f"<b>{E(label)}</b>{flag}</div>"
             + (f"<div>{self.tickbar(p['calendar'], *self.flags(p['calendar'], p))}</div>" if p.get("calendar") else "")]
        if p.get("account"):
            o.append(f"<div class=mut>{E(p['account'])}</div>")
        if p.get("why"):
            o.append(f"<p class=mut>{E(p['why'])}</p>")
        if p.get("attach"):
            o.append(f"<p class=att><b>Attach:</b> {E(self.text(p['attach']))}</p>")
        o.append(self.copy("Main post" if ch == "x" else "Post", text, ck, where=label))
        if (film_thread and not self.data.get("older_film")
                and SKILLS_CREDIT not in (replies[0] if replies else "").splitlines()):   # film-launch x-posts.md, reply 1
            self.warn.append(f"{label}: reply 1 lacks the film skills credit line")
        for i, r in enumerate(replies, 1):
            o.append(self.copy(f"Reply {i}", r, ck, where=f"{label} reply {i}"))
        if p.get("firstComment"):
            o.append(self.copy("First comment", self.text(p["firstComment"]), "chars", where=label))
        o.append(self.images(p.get("images"), label))
        for f in p.get("files", []):
            o.append(self.file_line(f, label))
        if p.get("notes"):
            o.append(f"<p class=mut>{E(self.text(p['notes']))}</p>")
        o.append("</article>")
        return "".join(o), d or ""

    # ---------- sections ----------
    def build(self):
        D = self.data
        F = D["film"]
        key = F.get("key") or re.sub(r"\W+", "-", F["title"].lower()).strip("-")
        sec, nav = [], []
        ask = False
        questions = []

        def section(id_, title, body, note=""):
            if body:
                nav.append((id_, title))
                sec.append(f"<section id={id_}><h2>{E(title)}</h2>{f'<p class=mut>{E(note)}</p>' if note else ''}{body}</section>")

        rel_ = F.get("release") or {}
        rd, rt, rflag = self.resolve("release", rel_.get("date"), rel_.get("time"), rel_.get("calendar"))
        if not rel_.get("calendar") and (rel_.get("date") or rel_.get("time")) and self.cal_rows:
            self.warn.append("film.release: a date or time typed into the page; name the calendar row (film.release.calendar) so the release slot comes from the calendar")
        status = F.get("status", "draft")
        if status not in STATUSES:
            self.err.append(f"film.status '{status}' is not one of {', '.join(STATUSES)}")

        # timeline
        items = []
        seen = set()
        for it in D.get("timeline", []):
            d, t, flag = self.resolve(f"timeline: {it.get('what', '')[:40]}", it.get("date"), it.get("time"), it.get("calendar"))
            seen.add(it.get("calendar"))
            items.append((d or "", t or "", it.get("when"), it.get("channel", ""), self.text(it.get("what")), flag, it.get("done"),
                          self.tickbar(it["calendar"], *self.flags(it["calendar"], it)) if it.get("calendar") else ""))
        for r in self.film_rows():
            if r["id"] in seen or r.get("channel") == "task":
                continue
            head = clip(r.get("title") or (r.get("text") or "").split("\n")[0], 90)
            kind = r.get("kind") or ""
            what = kind if not head or head.lower() in kind.lower() else (f"{kind}: {head}" if kind else head)
            items.append((r.get("date") or "", r.get("time") or "", None, r.get("channel", ""), what, CAL_OK, None,
                          self.tickbar(r["id"], *self.flags(r["id"], r))))
        items.sort(key=lambda x: (x[0] == "" and x[2] is None, x[0] or "0000", x[1]))
        today = dt.date.today().isoformat()
        tl = "".join(
            f"<li class='{'past' if (d and d < today) or done else ''}{' today' if d == today else ''}'><div class=tw>{E(when or fmt_date(d) or 'no date')}"
            f"<span class=mut> {E(t or ('' if when else 'any time'))}</span></div><div><span class='chip ch-{E(ch)}'>{E(CHANNELS.get(ch, ch) or 'step')}</span> {E(what)} {flag} {tk}</div></li>"
            for d, t, when, ch, what, flag, done, tk in items)
        section("timeline", "Timeline", f"<ol class=tl>{tl}</ol>" if items else "",
                "✓ cal: the date comes from the posts calendar, the single source of dates. Times are " + (rel_.get("tz") or "PT") + ". Greyed rows are past. Each row has its status (scheduled / posted / to do) and two tickboxes; your ticks stay in this browser.")

        # film and files
        body = []
        pl = D.get("player") or {}
        if pl.get("path"):
            p = self.path(pl["path"])
            poster = self.path(pl.get("poster")) if pl.get("poster") else None
            if poster and not poster.is_file() and pl.get("expected") != "coming":
                self.err.append(f"player poster missing: {poster.name}")
            if p.is_file():
                body.append(f"<video controls preload=metadata playsinline src='{E(self.rel(p))}'"
                            + (f" poster='{E(self.rel(poster))}'" if poster and poster.exists() else "") + "></video>"
                            f"<p class=mut>{E(pl.get('label') or p.name)} · paused; press play to watch.</p>")
            else:
                if pl.get("expected") != "coming":
                    self.err.append(f"player missing: {p.name}")
                body.append(f"<div class=imgph>player file missing: {E(pl['path'])}</div>")
        for f in D.get("files", []):
            body.append(self.file_line(f, "files"))
        section("film", "The film", "".join(body))

        # finish: the 4K master, the upload file, FINAL.md, the recipe and the journal (film-finish writes them)
        section("finish", "Finish", self.finish_body(), "Written by film-finish. A file not made yet is marked coming. "
                "PDF limits: recipe under 7.5 MB, journal under 7.9 MB (MB = 1,000,000 bytes).")

        # upload settings
        U = D.get("upload") or {}
        ub = []
        if U.get("settings"):
            rows = "".join(f"<tr><th>{E(s.get('key', ''))}</th><td>{E(self.text(s.get('value')))}"
                           + (f"<div class=mut>{E(self.text(s['note']))}</div>" if s.get("note") else "") + "</td></tr>"
                           for s in U["settings"])
            ub.append(f"<div class='ucard wide'><h3>{E(U.get('platform', 'YouTube'))} upload form</h3><table class=kv>{rows}</table></div>")
        if U.get("disclosure"):
            dd = U["disclosure"]
            ub.append(f"<div class='ucard'><h3>Altered or synthetic content</h3><p class=big>{E(dd.get('answer', ''))}</p><p>{E(self.text(dd.get('reason')))}</p></div>")
        if U.get("endScreen"):
            es = U["endScreen"]
            span = f"<p class=big>{E(es['from'])} to {E(es.get('to', ''))}</p>" if es.get("from") else ""
            ub.append(f"<div class='ucard'><h3>End screen</h3>{span}<p>{E(self.text(es.get('text')))}</p></div>")
        if U.get("captions"):
            cb = "".join(self.file_line(dict(c, label=c.get("language", c.get("label", ""))), "captions") for c in U["captions"])
            ub.append(f"<div class='ucard wide'><h3>Captions</h3>{cb}</div>")
        if U.get("thumbnails"):
            picks, defaults, paths = [], [], []
            for th in U["thumbnails"]:
                p = self.path(th["path"])
                if not p.is_file():
                    if th.get("expected") != "coming":
                        self.err.append(f"thumbnail missing: {th['path']}")
                    continue
                val = th["path"]
                if th.get("recommended"):
                    defaults.append(val)
                picks.append(dict(value=val, src=self.rel(p), why=th.get("note", ""),
                                  caption=E(th.get("label") or p.name) + " · " + human(p.stat().st_size)))
                btn, line = path_ui(p)
                paths.append(f"<div class=file>{line}{btn}</div>")
            if picks:
                if len(defaults) != 1 or len({i["value"] for i in picks}) != len(picks):
                    self.err.append("upload.thumbnails: give unique paths and recommend one available file")
                else:
                    ask = True
                    choice = kit.pick("thumbnail", "Which thumbnail should lead?", picks, defaults[0],
                                      also=["Rework"], context=U.get("thumbnailsNote", ""))
                    ub.append(f"<div class='ucard wide'>{choice}{''.join(paths)}</div>")
        if U.get("platform", "YouTube") == "YouTube":
            # every long film is a Premiere with a pinned comment; Shorts neither (director, 12 Dec 2026: "yes,
            # premiere and pinned comment for all")
            ask = True
            ub.append("<div class='ucard wide'>" + kit.choice(
                "premiere", "Schedule the film as a YouTube Premiere?", ["Premiere", "Plain scheduled upload"],
                "Premiere" if U.get("premiere", True) else "Plain scheduled upload",
                context="Your default for every long film (12 Dec 2026), set up a week before release (13 Dec 2026). Shorts are never Premieres.") + "</div>")
            pc = self.path(U.get("pinnedComment") or "youtube/PINNED-COMMENT.txt")
            if pc.is_file():
                ub.append("<div class='ucard wide'><h3>Pinned comment</h3><p class=mut>Post it on the watch page once the "
                          "Premiere is live, then ⋮ → Pin.</p>"
                          + self.copy("PINNED-COMMENT.txt", pc.read_text(encoding="utf-8").strip(), limit=1000, where="pinned comment")
                          + "</div>")
            else:
                self.warn.append(f"no pinned comment: {self.rel(pc)} (film-launch templates/PINNED-COMMENT.txt)")
        section("upload", "Upload settings", f"<div class=ugrid>{''.join(ub)}</div>" if ub else "")

        # checklist
        ck = D.get("checklist", [])
        if ck:
            lis = "".join(f"<li><label><input type=checkbox data-k='{E(key)}:{E(c.get('id') or str(i))}'{' checked data-default=1' if c.get('done') else ''}>"
                          f"<span>{E(self.text(c.get('text')))}</span></label></li>" for i, c in enumerate(ck))
            section("checklist", "Checklist", f"<ul class=ck>{lis}</ul><p class=mut>Ticks are kept in this browser only (localStorage). <button class=sm id=ckreset>Clear ticks</button></p>")
        ar = self.after_release()
        if ar:
            lis = "".join(f"<li><label><input type=checkbox data-k='{E(key)}:after-{E(c.get('id') or str(i))}'>"
                          f"<span>{E(self.text(c.get('text')))}</span></label></li>" for i, c in enumerate(ar))
            section("after", "After release", f"<ul class=ck>{lis}</ul>")

        # Buffer: the draft state of the long film and of the film's X and LinkedIn posts, from the ledger (read only)
        section("buffer", "Buffer", self.buffer_body())

        # YouTube pack
        Y = D.get("youtube") or {}
        yb = []
        for i, t in enumerate(self.titles(Y.get("titles")), 1):
            yb.append(self.copy(f"Title {i}" + (" · recommended" if t.get("recommended") else ""), t["text"], "title", where=f"title {i}"))
            if t.get("why"):
                yb.append(f"<p class='mut why'>{E(t['why'])}</p>")
        desc = self.text(Y.get("description"), "youtube.description")
        if Y:
            yb.append(self.copy("Description", desc, "description"))
        if Y.get("hashtags") or desc:
            last = desc.splitlines()[-1] if desc else ""
            ht = self.text(Y.get("hashtags")) or (last if last.startswith("#") else "")
            yb.append(self.copy("Hashtags", ht, "chars", limit=0))
        yb.append(self.copy("Tags", self.text(Y.get("tags"), "youtube.tags"), "tags"))
        if Y.get("link"):
            yb.insert(0, f"<p><b>Public:</b> <a href='{E(Y['link'])}'>{E(Y['link'])}</a></p>")
        section("youtube", "YouTube", "".join(b for b in yb if b))

        # X, LinkedIn, other posts
        def posts_section(id_, title, lst, kind, note=""):
            if lst:
                cards = sorted((self.post(p, kind, film_thread=id_ == "x") for p in lst), key=lambda c: c[1] or "9999")
                section(id_, title, "".join(c[0] for c in cards), note)
        posts_section("x", "X", D.get("x", []), "x", "Estimated standard X count. Confirm links and emoji in the composer.")
        posts_section("linkedin", "LinkedIn", D.get("linkedin", []), "linkedin", "Check final counts in the composer.")
        groups = {}
        for p in D.get("posts", []):
            groups.setdefault(p.get("group", "Other posts"), []).append(p)
        for gi, (g, lst) in enumerate(groups.items()):
            posts_section(f"posts{gi}", g, lst, "x", (D.get("postsNotes") or {}).get(g, ""))

        # submissions
        sb = "".join(f"<div class=card><div class=ch><b>{E(s['site'])}</b> <a href='{E(s.get('url', ''))}'>{E(s.get('url', ''))}</a></div>"
                     + "<table class=kv>" + "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td><td><button class=sm data-copy='{E(b)}'>Copy</button></td></tr>" for a, b in s.get("fields", []))
                     + "</table></div>" for s in D.get("submissions", []))
        section("submit", "Submissions", sb)

        # Shorts
        S = D.get("shorts", [])
        if S:
            cards = []
            for s in S:
                (yd, _, yflag), (xd, xt, xflag), xrow = self.short_dates(s)
                public = bool((s.get("youtube") or {}).get("link"))
                cards.append((yd or ("0000" if public else "9999"), self.short_card(s, yd, yflag, xd, xt, xflag, xrow)))
            cards.sort(key=lambda c: c[0])
            pub = sum(1 for s in S if (s.get("youtube") or {}).get("link"))
            section("shorts", f"Shorts ({len(S)})", f"<div class=sgrid>{''.join(c[1] for c in cards)}</div>",
                    (D.get("shortsNote") or "") + f" {pub} of {len(S)} have a public link. Players load metadata and stay paused on the opening frame.")

        # decisions and missing
        dec = D.get("decisions", [])
        if dec:
            choices = []
            for i, entry in enumerate(dec):
                d = entry if isinstance(entry, dict) else {"text": entry}
                label = self.text(d.get("text"))
                if d.get("status") == "decided":
                    choices.append(f"<p>{E(label)} · {E(d.get('who', ''))} {E(d.get('date', ''))}</p>")
                    continue
                opts = d.get("options") or ["Accept proposal", "Revisit"]
                default = d.get("default") or ("Revisit" if not d.get("options") else None)
                if not isinstance(opts, list) or default not in opts or len(set(opts)) != len(opts):
                    self.err.append(f"decision {i + 1}: give distinct options and one matching default")
                    continue
                did = d.get("id") or f"decision-{i}"
                if d.get("media"):
                    media = self.path(d["media"])
                    if not media.is_file():
                        self.err.append(f"decision {did}: missing media {media.name}")
                        continue
                    choices.append(kit.choice(did, label, opts, default, media=[{"src": self.rel(media)}]))
                    ask = True
                else:
                    questions.append(dict(id=did, question=label, options=opts, default=default))
            section("record", "Decisions", "".join(choices))
            if questions:
                nav.append(("decide", "Decide"))
        miss = D.get("missing", [])
        if miss:
            section("missing", "Not there yet", "<ul class=miss>" + "".join(f"<li>{E(self.text(m))}</li>" for m in miss) + "</ul>")

        # links
        lk = []

        def local_ok(url, expected="", to=None):
            """True when the link can be live. A missing local file is an error (to=self.warn: a warning) unless this
            run writes it or it is marked coming; then the label is shown without a link, so the page check passes."""
            if not url or url.startswith("#") or re.match(r"[a-z][a-z0-9+.-]*:", url, re.I):
                return True
            p = self.path(url.split("#")[0])
            if p.exists() or p.resolve() in self.makes:
                return True
            if str(expected).lower() != "coming":
                (self.err if to is None else to).append(f"broken local link: {url}")
            return False

        def item(href, label, live, rest=""):
            tag = f"<a href='{E(href)}'>{label}</a>" if live else f"{label} <span class='chip warn'>coming</span>"
            return f"<li>{tag}{rest}</li>"

        if self.cal.get("page"):
            live = local_ok(self.cal["page"], to=self.warn)   # another tool builds it: a warning, as for the calendar data
            lk.append(item(self.rel(self.path(self.cal["page"])), "The posts calendar", live, " <span class=mut>(every film, "
                           "every channel; the single source of dates; read, never written, by this page)</span>"))
        if self.cal.get("shortsPage"):
            live = local_ok(self.cal["shortsPage"], to=self.warn)
            lk.append(item(self.rel(self.path(self.cal["shortsPage"])), "The Shorts calendar", live))
        for l in D.get("links", []):
            live = local_ok(l.get("url", ""), l.get("expected", ""))
            if not l.get("url"):
                continue
            u = l["url"] if re.match(r"[a-z][a-z0-9+.-]*:|#", l["url"], re.I) else self.rel(self.path(l["url"]))
            lk.append(item(u, E(l["label"]), live, (" <span class=mut>" + E(l["note"]) + "</span>") if l.get("note") else ""))
        section("links", "Links", f"<ul class=links>{''.join(lk)}</ul>" if lk else "")

        # header
        diffs = ""
        if self.diffs:
            diffs = ("<div class='box warnbox'><b>The page's data disagree with the calendar on " + str(len(self.diffs)) + " date(s).</b> "
                     "The page shows the calendar's date; fix publish.json (or the calendar, if the calendar is wrong).<ul>"
                     + "".join(f"<li>{E(l)}: page {E(fmt_date(a))}, calendar <b>{E(fmt_date(b))}</b></li>" for l, a, b in self.diffs) + "</ul></div>")
        if self.weeks:
            diffs += ("<div class='box warnbox'><b>One release a week: the calendar has two or more film releases in the same week.</b> "
                      "Move one in the calendar, through its own builder; this page changes nothing.<ul>"
                      + "".join(f"<li>ISO week {y}-W{w:02d}: " + "; ".join(f"{E(fmt_date(d))} {E(i)} ({E(clip(t, 60))})" for i, d, t in v) + "</li>"
                                for y, w, v in self.weeks) + "</ul></div>")
        links = "".join(f"<a class=pill href='{E(l['url'])}'>{E(l['label'])}</a>" for l in F.get("links", []))
        social = (f"<b>All files are in {E(tilde(SOCIAL_ROOT))}</b>" + ("" if SOCIAL_STATE == "ok" else f" <span class=mut>({E(SOCIAL_STATE)})</span>")
                  if SOCIAL_ROOT else f"<span class=mut>Social folder: {E(SOCIAL_STATE)}</span>")
        countdown = ""
        if rd:
            n = (dt.date.fromisoformat(rd) - dt.date.today()).days
            countdown = {0: "today", 1: "tomorrow", -1: "yesterday"}.get(n, f"in {n} days" if n > 0 else f"{-n} days ago")
        sub = f"<p class=sub>{E(F['subtitle'])}</p>" if F.get("subtitle") else ""
        summary = f"<p>{E(self.text(F['summary']))}</p>" if F.get("summary") else ""
        head = (f"<header><div class=top><span class='release-status st-{E(status.replace(' ', '-'))}'>{E(STATUSES.get(status, status))}</span>"
                f"<span><button id=exportticks class=sm title='copy your scheduled and posted ticks as JSON'>Export ticks</button> <button id=theme class=sm title='light, dark or the system setting'>Theme: auto</button></span></div>"
                f"{kit.header('Release', F['title'])}{sub}"
                f"<p class=allfiles>{social}</p>"
                f"<div class=rel><div><span class=mut>Release</span><b>{E(fmt_date(rd) or rel_.get('label') or 'no date yet')}</b>"
                f"<span class=mut>{E(rt or '')} {E((rel_.get('tz') or 'PT') if rt else '')} {E(countdown)}</span> {rflag}</div>"
                + (f"<div class=mut>{E(self.text(rel_.get('note')))}</div>" if rel_.get("note") else "")
                + f"</div>{summary}"
                f"<div class=pills>{links}</div></header>")
        navh = "<nav>" + "".join(f"<a href=#{i}>{E(t)}</a>" for i, t in nav) + "</nav>"
        built = kit.stamp()
        foot = (f"<footer class=mut>Built by film-publish's build_publish_page.py from {E(self.src.name)}. Nothing on this page posts, "
                "schedules or plays anything by itself. Edit the data, then rebuild.</footer>")
        meta = dict(project=key, page="publish", checkpoint="release", built=built)
        bar = kit.decisions(questions, **meta) if questions else kit.decision_bar(**meta) if ask else None
        content = head + diffs + navh + "".join(sec) + foot
        # The manual theme switch uses the same palettes as pagekit's system preference.
        palettes = re.findall(r":root\{([^{}]+)\}", kit.CSS)
        themes = "".join(f":root[data-theme={mode}]{{{rules}}}"
                         for mode, rules in zip(("light", "dark"), palettes))
        return kit.page((F.get("short") or F["title"]) + " release", content, store=key + ":publish",
                        generated_by="film-publish scripts/build_publish_page.py", decisions=bar,
                        styles=themes + CSS, script=JS, built=built)

    def finish_body(self):
        Fi = self.data.get("finish") or {}
        o = []
        if Fi.get("final"):
            o.append(self.file_line({"label": "FINAL.md", "path": Fi["final"], "expected": Fi.get("finalExpected", "")}, "finish.final"))
        for k, lab in (("master", "4K master"), ("upload", "Upload file"), ("xUpload", "X encode")):
            if Fi.get(k):
                f = Fi[k] if isinstance(Fi[k], dict) else {"path": Fi[k]}
                o.append(self.file_line(dict(f, label=f.get("label") or lab), f"finish.{k}"))
        for k, lab, lim in (("recipe", "Recipe", 7_500_000), ("journal", "Production journal", 7_900_000)):
            d = Fi.get(k) or {}
            for part in ("pdf", "html", "md"):
                if not d.get(part):
                    continue
                f = {"path": d[part], "expected": d.get("expected", "")}
                o.append(self.file_line(dict(f, label=f"{lab} {part.upper()}"), f"finish.{k}.{part}"))
                q = self.path(d[part])
                if part == "pdf" and q and q.is_file() and q.stat().st_size >= lim:
                    self.warn.append(f"finish.{k}.pdf: {human(q.stat().st_size)}, at or over the {human(lim)} limit")
        if Fi.get("note"):
            o.append(f"<p class=mut>{E(self.text(Fi['note']))}</p>")
        return "".join(o)

    def buffer_body(self):
        """Rows: buffer.rows, else the release row and the calendar rows of the film's X and LinkedIn posts."""
        b = self.data.get("buffer")
        if b is None and self.ledger_state == "not configured":
            return ""
        b = b or {}
        ids = list(b.get("rows") or [])
        if not ids:
            rc = (self.data["film"].get("release") or {}).get("calendar")
            ids = ([rc] if rc else []) + [p["calendar"] for k in ("x", "linkedin") for p in self.data.get(k, []) if p.get("calendar")]
        ids = list(dict.fromkeys(ids))
        if self.ledger_state != "ok":
            return f"<p>Buffer ledger: {E(self.ledger_state)}.</p>" + (f"<p class=mut>{E(self.text(b['note']))}</p>" if b.get("note") else "")
        if not ids:
            return "<p class=mut>No rows to look up: name the release row (film.release.calendar) or list buffer.rows.</p>"
        cls = {"draft": "warn", "scheduled": "ok", "missing": "bad"}
        rows = []
        for i in ids:
            r, c = self.ledger.get(i), self.cal_rows.get(i) or {}
            st = (r or {}).get("status") or "not in Buffer"
            rows.append(f"<tr><th>{E(i)}</th><td>{E(CHANNELS.get(c.get('channel', ''), c.get('channel', '')) or (r or {}).get('channel', ''))}</td>"
                        f"<td><span class='chip {cls.get(st, '')}'>{E(st)}</span></td>"
                        f"<td class=mut>{E((r or {}).get('dueAt', ''))}</td><td class=mut>{E((r or {}).get('checkedAt', ''))}</td></tr>")
        return ("<table class=kv><tr><th>Row</th><td><b>Channel</b></td><td><b>In Buffer</b></td><td><b>Due (UTC)</b></td><td><b>Checked</b></td></tr>"
                + "".join(rows) + "</table><p class=mut>Read from the Buffer ledger, as of its last check; this page asks Buffer nothing. "
                "draft: waiting for the director; scheduled: in Buffer's queue; missing: no longer in Buffer; not in Buffer: no draft was "
                "pushed (upload by hand, or push a draft with the social folder's sync tool).</p>"
                + (f"<p class=mut>{E(self.text(b['note']))}</p>" if b.get("note") else ""))

    def titles(self, v):
        if not v:
            return []
        if isinstance(v, list):
            return [t if isinstance(t, dict) else {"text": t} for t in v]
        raw = self.text(v, "youtube.titles")
        out = []
        for line in raw.splitlines():
            m = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
            if m:
                out.append({"text": m.group(2).strip(), "recommended": not out})
            elif out and line.strip():
                why = re.sub(r"^\d+/\d+\s*·\s*", "", line.strip())
                out[-1]["why"] = (out[-1].get("why", "") + " " + why).strip()
        return out

    def short_card(self, s, yd, yflag, xd, xt, xflag, xrow):
        key = s.get("key", "")
        Y, X = s.get("youtube") or {}, s.get("x") or {}
        title = self.text(Y.get("title") or s.get("title"))
        f = self.path(s.get("file")) if s.get("file") else None
        if any(s.get(k) for k in ("cover", "poster", "thumbnail")):
            self.err.append(f"Short {key}: use the encoded opening frame and remove separate artwork")
        o = [f"<article class=short id='s-{E(key)}'>"]
        if f and f.is_file():
            o.append(f"<video controls playsinline preload=metadata src='{E(self.rel(f))}'></video>")
        else:
            o.append("<div class='imgph tall'>no file yet</div>")
            if f and s.get("expected") != "coming":
                self.err.append(f"Short {key}: missing {s['file']}")
        st = s.get("status") or ("public" if Y.get("link") else "")
        yid = Y.get("calendar") or "yts-" + key
        ytk = self.tickbar(yid, *self.flags(yid, Y, public=bool(Y.get("link")) or st in ("public", "posted")), label="YouTube ")
        xid = (xrow or {}).get("id") or X.get("calendar")
        xtk = self.tickbar(xid, *self.flags(xid, X), label="X ") if xid else ""
        ysch = bool(self.flags(yid, Y, public=bool(Y.get("link")) or st in ("public", "posted"))[0])
        wl = f"<div class=whenbig>YouTube {E(when_str(yd, '', ysch, True))}</div>" if yd else ""
        if xd:
            wl += f"<div class=whenbig>X {E(when_str(xd, xt))}</div>"
        o.append(f"<div class=sb>{wl}<div class=ch><b>{E(key)}</b>{f'<span class=chip>{E(st)}</span>' if st else ''}</div>"
                 f"<div class=stitle>{E(title)}</div>"
                 f"<div class=sd>YouTube <b>{E(fmt_date(yd) or ('public, date not recorded' if Y.get('link') else 'no date yet'))}</b> {yflag}</div>{ytk}"
                 + (f"<div class=sd>X <b>{E(fmt_date(xd))} {E(xt or '')}</b> {xflag}</div>{xtk}" if xd else "")
                 + (f"<div><a href='{E(Y['link'])}'>{E(Y['link'])}</a></div>" if Y.get("link") else "")
                 + (f"<div class=mut>{E(s['seconds'])} s</div>" if s.get("seconds") else ""))
        texts = [self.copy("Title", title, "short-title", where=f"Short {key} title")]
        if Y:
            texts.append(self.copy("Description", self.text(Y.get("description")), "description", where=f"Short {key} description"))
        if Y.get("hashtags"):
            texts.append(self.copy("Hashtags", self.text(Y["hashtags"]), "chars", limit=0))
        xtext = self.text(X.get("text")) or (xrow or {}).get("text", "")
        xrep = [self.text(r) for r in X.get("replies", [])] or list((xrow or {}).get("replies", []) or [])
        texts.append(self.copy("X post", xtext, "x", where=f"Short {key} X"))
        for i, r in enumerate(xrep, 1):
            texts.append(self.copy(f"X reply {i}", r, "x", where=f"Short {key} X reply {i}"))
        if s.get("linkedin"):
            texts.append(self.copy("LinkedIn", self.text(s["linkedin"]), "linkedin"))
        texts = "".join(t for t in texts if t)
        if s.get("notes"):
            texts += f"<p class=mut>{E(self.text(s['notes']))}</p>"
        if f and f.is_file():
            fbtn, fline = path_ui(f)
            o.append(f"{fbtn}{fline}")
        o.append("</div>")
        if texts:
            o.append(f"<details><summary>{'Texts and notes' if s.get('notes') else 'Texts'}</summary>{texts}</details>")
        o.append("</article>")
        return "".join(o)

    def after_release(self):
        """The after-release list: the data's own "afterRelease" items, and for a YouTube film always the pinned
        comment (director, 12 Dec 2026)."""
        ar = list(self.data.get("afterRelease", []))
        if (self.data.get("upload") or {}).get("platform", "YouTube") == "YouTube" and not any(c.get("id") == "pin" for c in ar):
            ar.insert(0, {"id": "pin", "text": "The director posts and pins the comment on the watch page (⋮ → Pin): "
                                                "the words in PINNED-COMMENT.txt, unchanged"})
        return ar

    def upload_txt(self):
        U = self.data.get("upload") or {}
        F = self.data["film"]
        lines = [f"UPLOAD SETTINGS · {F['title']}", f"(written by build_publish_page.py from {self.src.name}; edit that, then rebuild)", ""]
        for s in U.get("settings", []):
            lines.append(f"{s.get('key', '')}: {self.text(s.get('value'))}")
            if s.get("note"):
                lines.append(f"    {self.text(s['note'])}")
        if U.get("disclosure"):
            lines.append(f"Altered or synthetic content: {U['disclosure'].get('answer', '')}. {self.text(U['disclosure'].get('reason'))}")
        for c in U.get("captions", []):
            lines.append(f"Captions: {c.get('path')} ({c.get('language', '')}){'. ' + c['note'] if c.get('note') else ''}")
        if U.get("thumbnails"):
            lines.append("Thumbnails:")
            for t in U["thumbnails"]:
                lines.append(f"  {t.get('label', '')}: {t['path']}{' (recommended)' if t.get('recommended') else ''}{' · ' + t['note'] if t.get('note') else ''}")
        if U.get("endScreen"):
            es = U["endScreen"]
            lines.append(f"End screen: {es.get('from', '')} to {es.get('to', '')}. {self.text(es.get('text'))}".replace(":  to . ", ": "))
        if U.get("platform", "YouTube") == "YouTube":
            lines.insert(3, f"Premiere: {'yes (schedule it as a Premiere)' if U.get('premiere', True) else 'no (a plain scheduled upload)'}")
        ck = self.data.get("checklist", [])
        if ck:
            lines += ["", "CHECK BEFORE POSTING"] + [f"[{'x' if c.get('done') else ' '}] {self.text(c.get('text'))}" for c in ck]
        ar = self.after_release()
        if ar:
            lines += ["", "AFTER RELEASE"] + [f"[ ] {self.text(c.get('text'))}" for c in ar]
        return "\n".join(lines) + "\n"


CAL_OK = "<span class='flag ok' title='date and time from the posts calendar'>&#10003; cal</span>"
CHANNELS = {"x": "X", "youtube": "YouTube", "linkedin": "LinkedIn", "task": "Task", "instagram": "Instagram", "tiktok": "TikTok",
            "bluesky": "Bluesky", "site": "Site", "": ""}


def clip(t, n):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",.;:") + "…"


def fmt_date(d):
    if not d:
        return ""
    try:
        x = dt.date.fromisoformat(d)
    except ValueError:
        return d
    return x.strftime("%a ") + str(x.day) + x.strftime(" %b %Y")


def human(n):
    for u in ("bytes", "KB", "MB", "GB", "TB"):
        if n < 1000 or u == "TB":
            return f"{n:,.0f} {u}" if u == "bytes" else f"{n:,.1f} {u}"
        n /= 1000


CSS = """
:root{--fg:var(--ink);--mut:var(--mute);--acc:var(--accent);--li:var(--info);--x:var(--ink);--yt:var(--bad);--wbg:var(--chip);--shadow:none}
html{scroll-padding-top:56px}main{overflow-wrap:anywhere}section>h2{margin-top:0;border:0;padding:0}
#upload .pickgrid{grid-template-columns:repeat(auto-fit,minmax(min(100%,225px),1fr))}
.mut{color:var(--mut);font-size:13px}details.src{font-size:12px;color:var(--mut);margin-top:2px}details.src summary{cursor:pointer}details.src code{word-break:break-all}.sub{font-size:17px;color:var(--mut);margin:0 0 10px}
header{padding:8px 0 16px}.top{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center}
.release-status{font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase;padding:3px 12px;border-radius:999px;color:#fff;background:var(--mut)}
.st-published{background:var(--ok)}.st-scheduled{background:var(--li)}.st-draft{background:var(--warn)}.st-in-production{background:#7c4dff}
.rel{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:10px 0;box-shadow:var(--shadow)}
.rel b{font-size:19px;margin:0 8px}.pills{display:flex;flex-wrap:wrap;gap:6px}.pill{border:1px solid var(--line);border-radius:999px;padding:3px 12px;text-decoration:none;background:var(--card);font-size:14px}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:4px 14px;overflow-x:auto;white-space:nowrap;padding:8px 0;scrollbar-width:thin}nav a{font-size:14px;text-decoration:none;font-weight:600}
section{padding:22px 0 8px;border-bottom:1px solid var(--line)}
.box{border-radius:12px;padding:10px 16px;margin:12px 0}.warnbox{border:2px solid var(--warn);background:var(--wbg)}.warnbox ul{margin:6px 0 0;padding-left:20px}
.chip{display:inline-block;font-size:11.5px;font-weight:700;border-radius:999px;padding:1px 8px;border:1px solid var(--line);color:var(--mut);vertical-align:middle;white-space:nowrap}
.chip.ok{color:var(--ok);border-color:var(--ok)}.chip.warn{color:var(--warn);border-color:var(--warn)}.chip.bad{color:var(--bad);border-color:var(--bad)}
.chip.ch-x{color:var(--x)}.chip.ch-youtube{color:var(--yt);border-color:var(--yt)}.chip.ch-linkedin{color:var(--li);border-color:var(--li)}.chip.mode{color:var(--acc);border-color:var(--acc)}
.flag{font-size:11.5px;color:var(--warn);font-weight:700;margin-left:4px;white-space:nowrap}.flag.ok{color:var(--ok);font-weight:600}.flag.bad{color:var(--bad)}
ol.tl{list-style:none;margin:0;padding:0}ol.tl li{display:grid;grid-template-columns:190px minmax(0,1fr);gap:4px 14px;padding:7px 0;border-bottom:1px dashed var(--line)}
ol.tl li.past{opacity:.55}ol.tl li.today{background:var(--wbg);border-radius:8px;padding-left:6px}.tw{font-weight:600;overflow-wrap:anywhere}
video{width:100%;max-height:70vh;border-radius:10px;background:#000;display:block}
.file{display:flex;gap:10px;align-items:flex-start;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--line)}.file .fl{min-width:0;overflow-wrap:anywhere}
button{font:inherit;font-size:13px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:4px 12px;cursor:pointer;white-space:nowrap}button:hover{border-color:var(--acc)}button.done{border-color:var(--ok);color:var(--ok)}.sm{font-size:12px;padding:2px 10px}
.ugrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.ucard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;box-shadow:var(--shadow);min-width:0}.ucard.wide{grid-column:1/-1}
.big{font-size:18px;font-weight:700;margin:0 0 4px}
table.kv{border-collapse:collapse;width:100%}table.kv th,table.kv td{text-align:left;vertical-align:top;padding:7px 8px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}table.kv th{width:190px;color:var(--mut);font-weight:600;font-size:13.5px}
.tk{display:inline-flex;flex-wrap:wrap;gap:2px 12px;align-items:center;font-size:12.5px;margin:3px 0}.tk label{cursor:pointer;white-space:nowrap}.tk input{accent-color:var(--ok);width:15px;height:15px;vertical-align:-3px}
.st{font-size:11.5px;font-weight:700;border-radius:999px;padding:1px 9px;border:1px solid var(--line);white-space:nowrap;color:var(--mut)}.s-posted{color:#fff;background:var(--ok);border-color:var(--ok)}.s-scheduled{color:#fff;background:var(--li);border-color:var(--li)}
ul.ck{list-style:none;padding:0;margin:0}ul.ck li{padding:6px 0;border-bottom:1px solid var(--line)}ul.ck label{display:flex;gap:10px;align-items:flex-start;cursor:pointer}ul.ck input{width:19px;height:19px;margin-top:2px;flex:none;accent-color:var(--ok)}ul.ck input:checked+span{color:var(--mut);text-decoration:line-through}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:10px 0;box-shadow:var(--shadow)}.ch{display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center}.when{color:var(--mut);font-size:13.5px}.whenbig{font-size:18px;font-weight:700;margin:0 0 4px}.rp{font:12.5px ui-monospace,monospace;word-break:break-all}.rp .rd{color:var(--mut)}
.blk{margin:8px 0}.bh{display:flex;gap:8px;align-items:center;font-size:13px;color:var(--mut);flex-wrap:wrap}.bh .lab{font-weight:700;color:var(--fg)}.bh .n{margin-left:auto;font-variant-numeric:tabular-nums}.n.bad{color:var(--bad);font-weight:700}
textarea{width:100%;font:14px/1.5 system-ui,sans-serif;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;resize:vertical;margin-top:4px}textarea:focus{outline:2px solid var(--acc);outline-offset:-1px}
.att{font-size:13.5px}.imgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;margin:8px 0}.imgs img{width:100%;border-radius:6px;display:block}
.imgph{border:1px dashed var(--line);border-radius:8px;padding:18px;text-align:center;color:var(--mut);font-size:13px}.imgph.tall{aspect-ratio:9/16;display:flex;align-items:center;justify-content:center}
.sgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.short{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px;display:grid;grid-template-columns:110px minmax(0,1fr);gap:10px;align-items:start;box-shadow:var(--shadow)}
.short video{width:110px;aspect-ratio:9/16;object-fit:contain;border-radius:8px;max-height:none}.short details{grid-column:1/-1}.sb{min-width:0;overflow-wrap:anywhere}.stitle{font-weight:600;margin:4px 0}.sd{font-size:13.5px}
details summary{cursor:pointer;font-weight:600;font-size:13.5px;color:var(--acc);margin:6px 0}
ul.miss,ul.links{list-style:none;padding:0}ul.miss li,ul.links li{padding:7px 0;border-bottom:1px solid var(--line)}
ul.miss li::before{content:"\\25CB  ";color:var(--warn)}
footer{margin-top:30px}
@media (max-width:720px){h1{font-size:24px}.ugrid{grid-template-columns:1fr}ol.tl li{grid-template-columns:1fr;gap:0}table.kv th{width:auto;display:block;border-bottom:0;padding-bottom:0}table.kv td{display:block;padding-top:2px}table.kv tr{display:block;border-bottom:1px solid var(--line)}table.kv td,table.kv th{border-bottom:0}
.sgrid{grid-template-columns:1fr}.short{grid-template-columns:96px minmax(0,1fr)}.short video{width:96px}.rel b{margin:0 4px}}
"""

JS = r"""
(function(){
var URLRE=/https?:\/\/\S+|\[[^\]\n]{0,40}link\]/g;
function xlen(t){t=(t||'').normalize('NFC').replace(URLRE,'xxxxxxxxxxxxxxxxxxxxxxx');var n=0;for(var ch of t){var c=ch.codePointAt(0);n+=(c<=4351||(c>=8192&&c<=8205)||(c>=8208&&c<=8223)||(c>=8242&&c<=8247))?1:2}return n}
function fmt(n){return n.toLocaleString('en-US')}
function taglen(t){const tags=t.split(',').map(x=>x.trim()).filter(Boolean);return Math.max(0,tags.length-1)+tags.reduce((sum,x)=>sum+Array.from(x).length+(x.includes(' ')?2:0),0)}
function count(ta){var s=ta.parentNode.querySelector('.n');if(!s)return;var lim=parseInt(s.dataset.limit||'0',10);var n=s.dataset.mode==='x'?xlen(ta.value):s.dataset.mode==='tags'?taglen(ta.value):Array.from(ta.value).length;s.textContent=fmt(n)+(lim?'/'+fmt(lim):'');s.classList.toggle('bad',!!lim&&(n>lim||(['title','short-title'].includes(s.dataset.mode)&&n===lim)))}
function grow(ta){if(!ta.offsetParent)return;ta.rows=1;ta.style.height='auto';ta.style.height=Math.min(ta.scrollHeight+2,520)+'px'}
function flash(b){var o=b.textContent;b.textContent='Copied';b.classList.add('done');setTimeout(function(){b.textContent=o;b.classList.remove('done')},1200)}
function copyText(t,b){function fallback(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');flash(b)}catch(e){}a.remove()}
 if(navigator.clipboard&&window.isSecureContext!==false){navigator.clipboard.writeText(t).then(function(){flash(b)},fallback)}else fallback()}
document.querySelectorAll('.blk textarea').forEach(function(ta){count(ta);ta.addEventListener('input',function(){count(ta);grow(ta)});});
document.querySelectorAll('details').forEach(function(d){d.addEventListener('toggle',function(){d.querySelectorAll('textarea').forEach(grow)})});
document.querySelectorAll('.blk textarea').forEach(grow);
document.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;
 if(b.hasAttribute('data-copyblk')){copyText(b.closest('.blk').querySelector('textarea').value,b)}
 else if(b.dataset.copy!==undefined){copyText(b.dataset.copy,b)}});
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
function put(k,v){try{if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){}}
document.querySelectorAll('ul.ck input').forEach(function(c){var v=get('film-publish:'+c.dataset.k);if(v!==null)c.checked=v==='1';
 c.addEventListener('change',function(){put('film-publish:'+c.dataset.k,c.checked?'1':'0')})});
var r=document.getElementById('ckreset');if(r)r.onclick=function(){document.querySelectorAll('ul.ck input').forEach(function(c){put('film-publish:'+c.dataset.k,null);c.checked=!!c.dataset.default})};
var TP='slopticks:';
function tval(b){var v=get(TP+b.dataset.kind+':'+b.dataset.row);return v===null?b.defaultChecked:v==='1'}
function trefresh(row){var sc=false,po=false;document.querySelectorAll('.tkb[data-row="'+row+'"]').forEach(function(b){if(b.dataset.kind==='posted')po=b.checked;else sc=b.checked});
 document.querySelectorAll('.st[data-row="'+row+'"]').forEach(function(e){e.textContent=po?'posted':sc?'scheduled':'to do';e.className='st '+(po?'s-posted':sc?'s-scheduled':'s-todo')})}
var seenT={};
document.querySelectorAll('.tkb').forEach(function(b){b.checked=tval(b);b.addEventListener('change',function(){put(TP+b.dataset.kind+':'+b.dataset.row,b.checked?'1':'0');trefresh(b.dataset.row)});
 if(!seenT[b.dataset.row]){seenT[b.dataset.row]=1;trefresh(b.dataset.row)}});
var ex=document.getElementById('exportticks');if(ex)ex.onclick=function(){var o={};document.querySelectorAll('.tkb').forEach(function(x){(o[x.dataset.row]=o[x.dataset.row]||{})[x.dataset.kind]=x.checked});
 try{for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k.indexOf(TP)===0){var q=k.slice(TP.length).split(':');var id=q.slice(1).join(':');(o[id]=o[id]||{})[q[0]]=localStorage.getItem(k)==='1'}}}catch(e){}
 var t=JSON.stringify({pageBuilt:((document.getElementById('pk-built')||{}).textContent||'').replace(/^built /,''),ticks:o,exported:new Date().toISOString()},null,1);copyText(t,ex)};
var th=document.getElementById('theme'),modes=['auto','light','dark'];
function apply(m){if(m==='auto')document.documentElement.removeAttribute('data-theme');else document.documentElement.setAttribute('data-theme',m);th.textContent='Theme: '+m}
apply(get('film-publish:theme')||'auto');
th.onclick=function(){var m=modes[(modes.indexOf(get('film-publish:theme')||'auto')+1)%3];put('film-publish:theme',m);apply(m)};
document.querySelectorAll('video').forEach(function(v){v.autoplay=false;v.removeAttribute('autoplay')});
})();
"""


def default_out(src):
    """Where the page goes without --out: the film's <final>/pages/publish.html (numbered-v1 layout), found through the
    nearest project.json above publish.json and its "paths" "final" (default 13-final); else ../pages/ when publish.json
    is in a launch/ folder; else beside publish.json."""
    for d in src.parents:
        pj = d / "project.json"
        if pj.is_file():
            try:
                final = (json.loads(pj.read_text(encoding="utf-8")).get("paths") or {}).get("final") or "13-final"
            except (ValueError, OSError, AttributeError):
                final = "13-final"
            if (d / final).is_dir():
                return d / final / "pages" / "publish.html"
            break
    if src.parent.name == "launch":
        return src.parent.parent / "pages" / "publish.html"
    return src.with_name("publish.html")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("data", type=Path, help="the film's publish.json (in the layout: 13-final/launch/publish.json)")
    ap.add_argument("--out", type=Path, help="the page to write; default <final>/pages/publish.html of the film found above "
                    "publish.json (project.json \"paths\" \"final\", default 13-final), else ../pages/publish.html when publish.json "
                    "is in a launch/ folder, else beside publish.json")
    ap.add_argument("--check", action="store_true", help="validate, write nothing")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--upload-txt", type=Path, help="also write the upload settings as plain text "
                    "(in the layout: 13-final/launch/youtube/UPLOAD.txt)")
    ap.add_argument("--social", type=Path, help="the social folder (overrides publish.json's socialDir); no default: "
                    "without either, the page says 'not configured' and shows each file's own path")
    a = ap.parse_args()
    src = a.data.resolve()
    out = (a.out or default_out(src)).resolve()
    pg = Page(src, out, a.social.expanduser().resolve() if a.social else None)
    pg.makes = {a.upload_txt.resolve()} if a.upload_txt else set()   # written by this run: a link to it is not broken
    try:
        page = pg.build()
    except ValueError as exc:
        sys.exit(f"failed: {exc}")
    for w in pg.warn:
        print("warning:", w)
    for ph, n in sorted(pg.placeholders.items()):
        print(f"placeholder: {ph} in {n} text(s) (replace before posting)")
        pg.warn.append(ph)
    for l, x, y in pg.diffs:
        print(f"calendar: {l}: page {x}, calendar {y} (the page shows the calendar's)")
    if pg.err or (a.strict and (pg.warn or pg.diffs)):
        sys.exit("failed:\n  " + "\n  ".join(pg.err or ["warnings with --strict"]))
    if a.check:
        print(f"ok: {src.name}, nothing written ({len(pg.warn)} warnings, {len(pg.diffs)} calendar differences)")
        return
    def write(p, s):
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".part")   # freeze.sh skips *.part
        tmp.write_text(s, encoding="utf-8")
        os.replace(tmp, p)
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, page)
    if a.upload_txt:
        write(a.upload_txt.resolve(), pg.upload_txt())
    print(f"ok: wrote {out} ({len(page) // 1024} KB, {len(pg.warn)} warnings, {len(pg.diffs)} calendar differences)")


if __name__ == "__main__":
    main()
