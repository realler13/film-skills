"""pagekit: the one page format for every page made for the director (the standard since 11 Dec 2026).

Every generate-now page, review page and decision page of every project is built with this kit, so they all look
and behave the same: the same header, the same cards, the same copy buttons, the same decision bar. A project's
builder holds only its own data and words; the look, the layout and the behaviour live here.

What a page gets from the kit:
- the look: one stylesheet (pagekit.css), light and dark from the system setting, a phone layout under 700 px;
- cards: a tick to mark a card made, settings line, numbered attachments drawn small but loaded from the original
  file (so a drag into the generator carries the full-size picture), Copy path, Copy prompt (copies the prompt's
  textContent, never innerText), the "Save as" name with its own copy button, the prompt folded with its word count;
- runnable cards only: cards whose files are missing go into one folded "Later (waiting for: X)" list;
- decisions next to their pictures (the director, 11 Dec 2026: "when you want a decision, that decision needs to
  come next to picture, I can't go up and down and up and down to get the number which you've decided to give to a
  picture"): choice() beside or directly under its picture or clip, pick() for a choice between pictures (each
  picture is a card with "Pick this" on it), decisions() only for questions with no picture; every one pre-ticked
  with my call, which is marked; a note box each; answers kept in localStorage; Copy JSON (with a fallback on
  file://), Save .json, Reset to defaults; nothing is sent anywhere;
- review media: tries side by side, pictures that open full size, videos in paused players (never autoplay; one
  plays at a time);
- md(): a small Markdown renderer for the project's own hand-written files.

Use it from a project builder:

    # Install the kit beside the project's builder with --install, or use PYTHONPATH.
    from pathlib import Path
    import pagekit as K
    body = K.header("Film · take batch 04 · generate now", "Takes to run now", "<p>...</p>")
    body += K.card("S01", "Opening")
    Path("09-takes/pages/generate-now-t04.html").write_text(K.page("Takes t04 · generate now", body, store="film:t04",
                                                                         generated_by="tools/build_t04.py"))

    python3 pagekit.py --install <project>/tools    copy the kit (pagekit.py, .css, .js) into a project
    python3 pagekit.py --version

Standard library only. The pages are local files: they load nothing from the network.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

VERSION = "1.2 (12 Dec 2026)"
HERE = Path(__file__).resolve().parent
CSS = (HERE / "pagekit.css").read_text(encoding="utf-8")
JS = (HERE / "pagekit.js").read_text(encoding="utf-8")

E = html.escape


# ---------------------------------------------------------------- text

def inline(t: str) -> str:
    """Escape, then `code`, **bold**, *italic* and [links](https://... or a relative path; other schemes stay text)."""
    t = E(t, quote=False)
    codes = []                        # code spans are set aside first, so a [link](x) inside one stays text

    def stash(m):
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"
    t = re.sub(r"`([^`]+)`", stash, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    # http(s) or a relative path; never another scheme, a //host link or a control character (browsers drop
    # leading control characters, so "\x01javascript:" would run)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s\"\x00-\x1f]+|(?![A-Za-z][\w+.-]*:)(?!//)[^)\s\"\x00-\x1f]+)\)",
               r'<a href="\2" rel="noopener">\1</a>', t)
    return re.sub(r"\x00(\d+)\x00", lambda m: "<code>" + codes[int(m.group(1))] + "</code>", t)


def md(text: str, shift: int = 1) -> str:
    """Render Markdown (headings shifted down by `shift`, paragraphs, lists, tables, fenced code, quotes, rules).
    Enough for a project's own files; not a general parser."""
    lines = text.splitlines()
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        s = ln.strip()
        if s.startswith("<!--"):
            while i < n and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<pre class="block">' + E("\n".join(buf)) + "</pre>")
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            lvl = min(6, len(m.group(1)) + shift)
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            head = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append(table(head, [[inline(c) for c in r] for r in rows], raw=True, head_raw=False))
            continue
        if s.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + md("\n".join(buf), shift) + "</blockquote>")
            continue
        lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", ln)
        if lm:
            ordered = lm.group(2)[0].isdigit()
            items = []
            while i < n:
                lm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", lines[i])
                if lm and (not items or len(lm.group(1)) < 2):
                    items.append(lm.group(3).strip())
                elif lines[i].strip() and lines[i].startswith("  ") and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if not s:
            i += 1
            continue
        buf = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,6}\s|```|\||>|([-*]|\d+\.)\s)", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if not buf:  # A lone pipe or an incomplete block is still text. Always consume a line.
            buf.append(s)
            i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
    return "\n".join(out)


def table(head, rows, raw=False, head_raw=False) -> str:
    """A table that scrolls sideways on a phone. Cells are escaped unless raw=True."""
    h = "".join(f"<th>{c if head_raw else inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c if raw else E(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


# ---------------------------------------------------------------- page frame

# Every page says when it was built, to the minute, on the director's clock (director, 12 Dec 2026: "please don't
# forget date-time stamp for all the htmls"). A date alone was not enough to tell two builds of one day apart.
STAMP_RE = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} PT")


def stamp(when: datetime | None = None) -> str:
    """The build stamp: 'YYYY-MM-DD HH:MM PT' (Pacific time, the director's clock)."""
    return (when or datetime.now()).astimezone(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M PT")


def page(title: str, body: str, *, store: str, generated_by: str = "", decisions: dict | None = None,
         styles: str = "", script: str = "", built: str | None = None, public: bool = False) -> str:
    """The whole HTML document. `store` names this page's ticks in localStorage, for example "<project>:<page>";
    decisions are kept under the bar's project and page. Keep both stable across rebuilds so ticks and answers survive. `decisions` is the value of
    decisions() when the page asks anything: its section goes before the sources line (or at the end), its bar
    is fixed at the bottom of the window. A page whose choices all sit on its pictures passes decision_bar(...).
    Every decision id must be unique on the page. `built` is the stamp shown at the top and exported as pageBuilt:
    stamp() by default, or the decision bar's; a date without the time is refused. public=True (a copy that leaves
    the studio) keeps the stamp in a <meta name="built"> tag instead of on the page."""
    built = built or (decisions or {}).get("meta", {}).get("built") or stamp()
    if not STAMP_RE.fullmatch(built):
        raise ValueError(f"built {built!r}: give the date and time, 'YYYY-MM-DD HH:MM PT' (use stamp())")
    gen = f"<!-- generated by {E(generated_by)}; do not edit -->\n" if generated_by else ""
    ids = re.findall(r'data-dec="([^"]*)"', body + (decisions or {}).get("html", ""))
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise ValueError(f"decision id used twice on this page: {', '.join(dup)}")
    if ids and not decisions:
        raise ValueError("this page has choices but no bar: pass decisions=decision_bar(...) or decisions(...)")
    dec_body, meta = ("", None)
    if decisions:
        dec_body, meta = decisions["html"], dict(decisions["meta"], built=built)
        k = body.rfind('<p class="src">')          # the decisions go before the sources line, which stays last
        if k >= 0:
            body, dec_body = body[:k] + dec_body + body[k:], ""
    meta_tag = ('<script type="application/json" id="pk-meta">' + json.dumps(meta).replace("</", "<\\/") + "</script>") if meta else ""
    body_class = ' class="has-bar"' if meta else ""
    shown = f'<p class="built" id="pk-built">built {E(built)}</p>'   # printed on public copies too (director, 13 Dec 2026)
    return (gen + '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark">'
            + (f'<meta name="built" content="{E(built)}"><meta name="audience" content="public">' if public else "") +
            f"<title>{E(title)}</title><style>{CSS}\n{styles}</style></head>"
            f'<body data-store="{E(store)}"{body_class}><main>{shown}{body}{dec_body}</main>'
            f"{meta_tag}<script>{JS}\n{script}</script></body></html>\n")


def header(eyebrow: str, h1: str, lede_html: str = "", how: list[str] | None = None) -> str:
    """The eyebrow line (project · round · page; page() adds the built stamp above it), the title, the lede (HTML) and the how-to list
    (HTML items: "<b>Order:</b> top to bottom")."""
    o = f'<p class="eyebrow">{E(eyebrow)}</p><h1>{E(h1)}</h1>'
    if lede_html:
        o += f'<div class="lede">{lede_html}</div>'
    if how:
        o += '<ul class="how">' + "".join(f"<li>{x}</li>" for x in how) + "</ul>"
    return o


def tick_bar(word: str = "done") -> str:
    """Clear ticks, and "N of M <word>"."""
    return f'<p class="tickbar"><button type="button" id="clearticks" class="sm">Clear ticks</button> <span id="tickcount" data-word="{E(word)}"></span></p>'


def section(title: str, inner: str, note: str = "") -> str:
    return f"<h2>{E(title)}</h2>" + (f'<p class="note">{note}</p>' if note else "") + inner


def sources(html_text: str) -> str:
    return f'<p class="src">{html_text}</p>'


# ---------------------------------------------------------------- cards

def copy_button(text: str, label: str = "Copy", small: bool = True) -> str:
    """A button that copies `text` (kept in data-text)."""
    return f'<button type="button" class="cp{" sm" if small else ""}" data-text="{E(text)}">{E(label)}</button>'


def attachments(refs: list[dict]) -> str:
    """Numbered attachments. Each ref: {"src": URL of the ORIGINAL file relative to the page (drawn small, dragged
    full size), "label": shown path, "copy": text Copy path copies (project-relative), "use": its role, "tag": "@name" (optional), "missing": text shown instead of the picture when the
    file does not exist yet}. Never point src at a thumbnail: the drag must carry the original."""
    o = []
    for i, r in enumerate(refs, 1):
        if r.get("missing"):
            pic = f'<span class="ph">{E(r["missing"])}</span>'
        else:
            pic = (f'<a class="att-a" href="{E(r["src"])}" target="_blank" rel="noopener" draggable="false">'
                   f'<img class="att-img" src="{E(r["src"])}" alt="" draggable="true" title="{E(r.get("label", r["src"]))}"></a>')
        tag = f'<b class="attag">{E(r["tag"])}</b> · ' if r.get("tag") else ""
        cp = copy_button(r["copy"], "Copy path") if r.get("copy") else ""
        o.append(f'<li><span class="n">{i}</span>{pic}<div>{tag}<code>{E(r.get("label", r.get("src", "")))}</code>'
                 f'<span class="use">{E(r.get("use", ""))}</span>{cp}</div></li>')
    return '<ol class="att">' + "".join(o) + "</ol>"


def card(cid: str, title: str, *, settings: str = "", refs: list[dict] | None = None, prompt: str | None = None,
         save_as: str | None = None, save_copy: str | None = None, tags: list[tuple[str, str]] | None = None,
         notes: list[str] | None = None, extra_html: str = "", tick: bool = True, prompt_open: bool = False,
         choice: dict | None = None) -> str:
    """One card to run. tags: [(text, kind)] with kind "first", "warn", "info" or "".
    save_as: the name to save the download as (shown); save_copy: what its button copies (default: save_as).
    notes: plain-text lines shown small under the settings (waits, what happens in post).
    choice: {"question", "options", "default", "context"}: a decision about this card's pictures, shown directly
    under them (id: the card id)."""
    t = "".join(f' <span class="tag {E(k)}">{E(x)}</span>' for x, k in (tags or []))
    head = (f'<label><input type="checkbox" class="done" data-id="{E(cid)}"> <b>{E(cid)}</b> {E(title)}</label>' if tick
            else f"<b>{E(cid)}</b> {E(title)}")
    o = [f'<article class="card" id="g-{E(cid)}"><header>{head}{t}</header>']
    if settings:
        o.append(f'<p class="set">{E(settings)}</p>')
    o += [f'<p class="wait">{E(n)}</p>' for n in (notes or [])]
    if refs:
        o.append(attachments(refs))
    if choice:
        o.append(_choice(cid, choice["question"], choice["options"], choice["default"], context=choice.get("context", "")))
    if prompt is not None or save_as:
        o.append('<p class="actions">')
        if prompt is not None:
            o.append(f'<button type="button" class="cp main" data-target="p-{E(cid)}">Copy prompt</button>')
        if save_as:
            o.append(f'<span class="saveas">Save as <code>{E(save_as)}</code> {copy_button(save_copy or save_as, "Copy name")}</span>')
        o.append("</p>")
    if prompt is not None:
        o.append(f'<details{" open" if prompt_open else ""}><summary>Prompt ({len(prompt.split())} words)</summary>'
                 f'<pre class="prompt" id="p-{E(cid)}">{E(prompt)}</pre></details>')
    o.append(extra_html + "</article>")
    return "".join(o)


def failed(row) -> bool:
    """Check explicit dispositions before resolving files or serialising director data."""
    if not isinstance(row, dict):
        return False
    if any(row.get(k) for k in ("failed", "rejected", "superseded", "retired", "replacedBy")):
        return True
    for key in ("status", "state", "verdict", "pictureStatus", "stillVerdict"):
        value = row.get(key)
        if isinstance(value, dict):
            if failed(value):
                return True
        elif re.match(r"^(?:fail(?:ed)?|reject(?:ed)?|redo|fix|drop(?:ped)?|discard(?:ed)?|superseded|retired)\b",
                      str(value or "").strip(), re.I):
            return True
    return False


def split_runnable(cards: list, missing) -> tuple[list, list]:
    """(runnable, later): a card is runnable when missing(card) is empty (every file it attaches exists)."""
    run, later = [], []
    for c in cards:
        if failed(c):
            continue
        (later if missing(c) else run).append(c)
    return run, later


def later(cards: list, missing, cid=lambda c: c["id"], title=lambda c: c.get("title", ""), name=lambda f: f) -> str:
    """The folded list of cards that cannot run yet: "Later (N cards, waiting for: X, Y)". `missing(card)` lists
    what each still needs; `name(f)` turns a missing file into what the director knows it as (a card id, a sheet)."""
    if not cards:
        return ""
    waits = sorted({name(f) for c in cards for f in missing(c)})
    items = "".join(f"<li><b>{E(cid(c))}</b> {E(title(c))}: waiting for {E(', '.join(dict.fromkeys(name(f) for f in missing(c))))}</li>" for c in cards)
    return (f'<details class="later" id="later"><summary><b>Later</b> ({len(cards)} card{"s" if len(cards) != 1 else ""}, '
            f'waiting for: {E(", ".join(waits))})</summary><p>Not runnable yet: something they attach is still to be made. '
            f"They move up into the list above when it lands.</p><ul>{items}</ul></details>")


# ---------------------------------------------------------------- review media

def _is_video(src: str) -> bool:
    return bool(re.search(r"\.(mp4|mov|webm|m4v)$", src, re.I))


def player(src: str, caption: str = "", pick: bool = False) -> str:
    """A paused video player: controls, metadata only, never autoplay; plays inline on a phone."""
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure class="{"pick" if pick else ""}"><video controls preload="metadata" playsinline src="{E(src)}"></video>{cap}</figure>')


def picture(src: str, caption: str = "", pick: bool = False, alt: str = "") -> str:
    """A picture that opens full size when clicked (src is the original file)."""
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return (f'<figure class="{"pick" if pick else ""}"><a href="{E(src)}" target="_blank" rel="noopener">'
            f'<img src="{E(src)}" alt="{E(alt)}" loading="lazy"></a>{cap}</figure>')


def tries(items: list[dict]) -> str:
    """Tries side by side (one column on a phone). items: {"src", "caption" (HTML), "pick"}; .mp4/.mov/.webm play
    in a paused player, anything else is a picture."""
    f = [player(i["src"], i.get("caption", ""), i.get("pick", False)) if _is_video(i["src"])
         else picture(i["src"], i.get("caption", ""), i.get("pick", False)) for i in items if not failed(i)]
    return '<div class="tries">' + "".join(f) + "</div>"


def review_card(cid: str, title: str, *, verdict: str = "", why: str = "", media: list[dict] | None = None,
                missing: str = "", checks: list[str] | None = None, extra_html: str = "",
                choice: dict | None = None, pick: dict | None = None) -> str:
    """A review card: recommendation for kept alternatives, the tries, or where the file will land, and what
    was checked. verdict "" shows "after your file lands".
    The decision goes on the card, never in a list further down:
    - pick={"question", "items": [{"value", "src", "caption", "why"}], "default", "also": [...]}: the tries become
      picture cards, each with "Pick this" on it (use this, not media, when the director chooses between tries);
    - choice={"question", "options", "default", "context"}: one decision directly under the media (keep or redo)."""
    if failed({"verdict": verdict}):
        return ""
    if media:
        media = [i for i in media if not failed(i)]
        if not media and not pick:
            return ""
    v = verdict.split()[0].lower() if verdict else ""
    vh = (f'<p class="myv v-{E(v)}"><b>My verdict: {E(verdict)}.</b> {E(why)}</p>' if verdict
          else "<p class=\"myv\"><b>My verdict:</b> after your file lands.</p>")
    if pick:
        body = _pick(cid, pick["question"], pick["items"], pick["default"], also=pick.get("also"), context=pick.get("context", ""))
    else:
        body = tries(media) if media else f'<div class="none">Not made yet.{(" It lands as <code>" + E(missing) + "</code>.") if missing else ""}</div>'
        if choice:
            body += _choice(cid, choice["question"], choice["options"], choice["default"], context=choice.get("context", ""))
    ch = (f'<details><summary>What I check</summary><ul>{"".join(f"<li>{E(x)}</li>" for x in checks)}</ul></details>' if checks else "")
    return f'<article class="card rv" id="r-{E(cid)}"><header><b>{E(cid)}</b> {E(title)}</header>{vh}{body}{ch}{extra_html}</article>'


# ---------------------------------------------------------------- decisions
#
# The director's rule (11 Dec 2026), word for word: "when you want a decision, that decision needs to come next to
# picture, I can't go up and down and up and down to get the number which you've decided to give to a picture."
# So: every decision about a picture or clip sits beside or directly under it (choice(media=...), review_card(choice=),
# card(choice=)); a choice between pictures is a set of picture cards with the choice on each card (pick()); and
# decisions() is only for questions that have no picture. No question list refers to pictures by number.

_PIC_BY_NUMBER = re.compile(
    r"\b(?i:pictures?|images?|pics?|stills?|frames?|tries|try|takes?|clips?|sheets?|versions?|options?|variants?|"
    r"thumbnails?|candidates?)\s*(#|(?i:no)\.?\s*)?(\d+|[A-H])\b(?!\s*(s|sec|seconds|px|%))")


def _dec_open(did: str, question: str, default: str, context: str = "", cls: str = "") -> str:
    return (f'<div class="dec{(" " + cls) if cls else ""}" id="dec-{E(did)}" data-dec="{E(did)}" data-id="{E(did)}" '
            f'data-question="{E(question)}" data-default="{E(default)}">'
            f'<p class="q"><span class="id">{E(did)}</span>{inline(question)}</p>'
            + (f'<p class="ctx">{inline(context)}</p>' if context else ""))


def _radio(did: str, opt: str, default: str, label_html: str | None = None) -> str:
    d = opt == default
    cls = ' class="isdef"' if d else ""
    mark = ' <span class="def">(my call)</span>' if d else ""
    return (f'<label{cls}><input type="radio" name="dec-{E(did)}" value="{E(opt)}"'
            f'{" checked" if d else ""}>{label_html if label_html is not None else inline(opt)}{mark}</label>')


def _note(did: str) -> str:
    return f'<textarea placeholder="Note (optional)" aria-label="Note for {E(did)}"></textarea>'


def _check_default(did, options, default):
    if len(set(options)) != len(options):
        raise ValueError(f"decision {did}: two options have the same text")
    if default not in options:
        raise ValueError(f"decision {did}: the default {default!r} is not one of its options")


def _media(items: list[dict]) -> str:
    return "".join(player(i["src"], i.get("caption", "")) if _is_video(i["src"]) else picture(i["src"], i.get("caption", ""))
                   for i in items)


def choice(did: str, question: str, options: list[str], default: str, *, media: list[dict] | None = None,
           context: str = "") -> str:
    """One decision about a picture or clip, placed with it. With media ([{"src", "caption"}]) the picture or the
    paused player sits on the left and the question with its options beside it (stacked on a phone: picture first,
    the choice directly under it). Without media, put the returned HTML directly under the picture it is about (a
    card does this with card(choice=) and review_card(choice=)). The default is pre-ticked and marked "my call"."""
    _check_default(did, options, default)
    ctl = _dec_open(did, question, default, context, "inline") + '<div class="opts">' + "".join(_radio(did, o, default) for o in options) + "</div>" + _note(did) + "</div>"
    if not media:
        return ctl
    return f'<div class="withmedia"><div class="wm-media">{_media(media)}</div>{ctl}</div>'


def pick(did: str, question: str, items: list[dict], default: str, *, also: list[str] | None = None,
         context: str = "") -> str:
    """A choice between pictures or clips: each one is a card carrying its own choice ("Pick this"), so nothing is
    chosen by a number or a letter from somewhere else on the page. items: [{"value": the answer this card gives (its
    file or take id), "src", "caption" (HTML), "why": my one line about it (optional)}]. also: answers that are not a
    picture ("Redo (note)", "None of these"), shown under the cards. default: one item's value or one of also."""
    items = [i for i in items if not failed(i)]
    values = [i["value"] for i in items] + list(also or [])
    _check_default(did, values, default)
    o = [_dec_open(did, question, default, context, "group"), '<div class="pickgrid">']
    for it in items:
        d = it["value"] == default
        med = player(it["src"]) if _is_video(it["src"]) else picture(it["src"])
        why = f'<p class="why">{inline(it["why"])}</p>' if it.get("why") else ""
        cap = f'<p class="pcap">{it.get("caption") or ("<code>" + E(it["value"]) + "</code>")}</p>'
        o.append(f'<div class="pk-item{" mine" if d else ""}">{med}{cap}{why}<div class="opts">'
                 + _radio(did, it["value"], default, f'<b>Pick this</b>') + "</div></div>")
    o.append("</div>")
    if also:
        o.append('<div class="opts also">' + "".join(_radio(did, a, default) for a in also) + "</div>")
    o.append(_note(did) + "</div>")
    return "".join(o)


def decision_bar(*, project: str, page: str, checkpoint: str, built: str | None = None) -> dict:
    """The fixed bar (answered count, Copy JSON, Save .json, Reset to defaults) for a page whose decisions sit on its
    pictures. Pass the result to page(decisions=). built: stamp() by default; page() checks it."""
    built = built or stamp()
    html_ = ('<textarea id="jsonout" readonly aria-label="Decisions as JSON"></textarea>'
             '<div class="bar" role="region" aria-label="Decisions"><span class="status" id="decstatus"></span>'
             '<button type="button" id="copyjson">Copy JSON</button>'
             '<button type="button" class="sec" id="savejson">Save .json</button>'
             '<button type="button" class="sec" id="usedefaults">Reset to defaults</button></div>')
    return {"html": html_, "meta": {"project": project, "page": page, "checkpoint": checkpoint, "built": built}}


def decisions(items: list[dict], *, project: str, page: str, checkpoint: str, built: str | None = None,
              intro: str = "Questions with no picture. Every one is pre-ticked with my call (marked <i>my call</i>); "
                           "the choices about pictures are on the pictures above. Change only what you disagree with, "
                           "then <b>Copy JSON</b> or <b>Save .json</b>.") -> dict:
    """A "Decide" section for questions that have NO picture (spend now? make the crowd sheet next?), and the bar.
    items: [{"id", "question", "context" (optional), "options": [...], "default": one of the options}]. A question
    about a picture or clip does not belong here: use choice() or pick() next to it. A question or option that names
    a picture by number or letter ("take 2", "picture B") is refused. Pass the result to page(decisions=)."""
    o = [f'<h2 id="decide">Decide</h2><p class="note">{intro}</p><div class="decisions" id="decisions">']
    for it in items:
        for t in [it["question"], it.get("context", "")] + list(it["options"]):
            m = _PIC_BY_NUMBER.search(t)
            if m:
                raise ValueError(f"decision {it['id']}: {t!r} names a picture by number ({m.group(0)!r}); put the choice "
                                 "next to the picture with choice() or pick() instead")
        _check_default(it["id"], it["options"], it.get("default"))
        o.append(_dec_open(it["id"], it["question"], it["default"], it.get("context", "")) + '<div class="opts">'
                 + "".join(_radio(it["id"], opt, it["default"]) for opt in it["options"]) + "</div>" + _note(it["id"]) + "</div>")
    o.append("</div>")
    bar = decision_bar(project=project, page=page, checkpoint=checkpoint, built=built)
    return {"html": "".join(o) + bar["html"], "meta": bar["meta"]}


_choice, _pick = choice, pick


# ---------------------------------------------------------------- install

def _install(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    for f in ("pagekit.py", "pagekit.css", "pagekit.js"):
        shutil.copy2(HERE / f, dest / f)
    print(f"pagekit {VERSION} copied into {dest}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--install":
        _install(Path(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "--version":
        print(VERSION)
    else:
        print(__doc__)
