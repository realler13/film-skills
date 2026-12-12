#!/usr/bin/env python3
"""build_web_pack.py: package reference-mode video jobs for a person to run by hand on a provider's website.

  python3 build_web_pack.py 09-takes/seedance/out/build/jobs --out 09-takes/seedance/out/web-r01
  python3 build_web_pack.py 09-takes/seedance/out/build/jobs --out 09-takes/seedance/out/web-r04 --ids S48 S50 \\
      --round r4 --budget 60 --notes 09-takes/seedance/notes-r04.json
  python3 build_web_pack.py 09-takes/seedance/jobs --out 09-takes/seedance/out/web-trial1 --root . \\
      --title "Sung takes" --save-to "09-takes/seedance/out/raw/"

Paths are those of film-project's layout (09-takes/seedance/ for this supplier; run from the film's root). The pack
holds copies of the media and the page, so PACK_DIR belongs in an out/ folder: 09-takes/seedance/out/web-rNN/.

JOBS_DIR holds one JSON file per job: the job files the adapted kit writes (<build>/jobs/<id>.json after
`shotbook build`, 09-takes/seedance/out/build/jobs/ in a film), or files written by hand from
templates/settings.json.tmpl (09-takes/seedance/jobs/, paths relative to the film's root). A job needs:

  id, prompt, duration (whole seconds), resolution, aspect_ratio,
  images: [first frame, reference sheet, (last frame)]   or, for a job with no reference sheet,
  first_frame (and optionally last_frame) with images: []
  audio: [the voice window]   (empty for a take with no voice)
  generate_audio: true|false  (the take's own sound: "sound on" or "sound off" on the site)
  optional: title, model_label, mode ("reference" or "image": picks the model line on the card),
            image_roles (one name per image, for an untested trial with more inputs, e.g. ["first frame",
            "face sheet", "prop sheet"]; without it, at most three images in the fixed roles above)

Paths inside a job are relative to --root (default: the nearest folder above JOBS_DIR that holds book.json, which is
the kit's book folder, 09-takes/seedance/; else two folders above JOBS_DIR; for hand-written jobs pass --root).

It writes PACK_DIR/<id>[-<title>]/ for each job with the files named in upload order:

  1-first-frame.png   2-face-sheet.png   [3-last-frame.png]   audio-<id>.wav   audio-<id>.mp3 (320 kb/s, in case the
  site refuses WAV)   prompt.txt   settings.txt

and PACK_DIR/index.html: one card per job with the images, an audio player, the settings line, a copy button for the
prompt and for the folder path, an optional note, and a done tick. Ticks are kept in the browser (localStorage), are
keyed per round (--round), and add up the seconds used; with --budget N the page shows them against N free seconds.

Checks before anything is written: every file a job names exists; the audio is as long as the job's duration (within
0.05 s) and is not silent; the prompt names every input (@Image1 ...) the job has. A failed check stops the build
(--force turns the failures into warnings on the card).

Notes file (--notes), optional: {"S48": {"note": "Run: the new first frame.", "state": "go"}, "S30": {"note": "Not
needed: the other take is already on the song.", "state": "skip"}}. States: go, wait, skip (skip greys the card and
leaves its seconds out of the plan).

Standard library and ffmpeg only. It writes only inside PACK_DIR (and the --generate-now file, when given), each file
beside its final name and then renamed.
It sends nothing and spends nothing: the person uploads, generates and downloads.

From the take plan (--plan) instead of a jobs folder:

  python3 build_web_pack.py --plan 06-production/shot-inputs.json --out 09-takes/seedance/out/web-r01 --round r1
  python3 build_web_pack.py --plan 06-production/shot-inputs.json --out 09-takes/seedance/out/web-r01 \\
      --generate-now 09-takes/generate-now.json

--plan reads every row of 06-production/shot-inputs.json (a list of rows, or {"shots": [...]}) whose `take` object has
supplier "seedance". The `take` object's schema is film-motion's (references/take-plan.md there); this script reads:
id (and title) from the row; take.approach "seedance-reference"; take.inputs.still (the first frame),
take.inputs.references (the face sheet, one file; none for a shot with no face, which runs as image-to-video) and
take.inputs.stem (the gated vocal window in 09-takes/seedance/media/, cut with cut_window.py; none with take.silent true); take.promptFile;
take.secondsPerOutput; take.outputs, take.retries, take.rate {amount, per, unit, read} and take.ceiling;
take.stillSha256; optional take.resolution and take.aspectRatio (default 720p and 16:9). Paths are relative to --root
(default: the folder holding project.json above the plan, else the plan's folder). It refuses "seedance-elements",
"seedance-start-end" and a reference row with more than one reference: those are untested and their one-clip trial is
written by hand. It checks the still's SHA-256 against take.stillSha256 (a different still makes the prompt stale) and
the cost at full retries ((outputs + retries) x seconds x rate.amount, or x rate.amount per output) against
take.ceiling. With --generate-now FILE (09-takes/generate-now.json) it merges the Seedance clips into the generate-now list that film-flow's
make_flow_cards.py writes ({"clips": [...]}), keeping every clip of another supplier; rows whose stillVerdict is not
GO, PASS or APPROVE are left out of it.

Generalised from the web-pack builder of a music video made in November 2026 (see the film-seedance skill).
"""
import argparse, hashlib, html, json, re, shutil, subprocess, sys
from pathlib import Path

CSS = """
:root{color-scheme:dark;--ink:#f3f0e9;--soft:#b5b5ac;--muted:#92988f;--line:#343931;--surface:#181c19;--green:#d3edb9;--orange:#f2a271;
--sans:system-ui,sans-serif;--mono:ui-monospace,"DejaVu Sans Mono",monospace;font-family:var(--sans);color:var(--ink);background:#101310}
*{box-sizing:border-box}body{margin:0}main{width:min(1280px,100%);margin:auto;padding:24px clamp(16px,3vw,40px) 64px}
h1{font-size:clamp(28px,4vw,44px);margin:0 0 8px}h2{font-size:18px;margin:0}.lead{color:var(--soft);max-width:85ch;line-height:1.55}
.label{font:600 10px/1.4 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--orange);margin:10px 0 4px}
.howto{border:1px solid var(--line);border-radius:10px;padding:12px 16px;background:var(--surface);margin:14px 0}.howto ol{color:var(--soft);line-height:1.6}
.budget{font:600 14px var(--mono);color:var(--green)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,580px),1fr));gap:14px;margin-top:16px}
article{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;min-width:0}article.skip{border-style:dashed}
article header{display:flex;align-items:center;gap:10px}.num{font:600 12px var(--mono);color:var(--orange)}
.pill{margin-left:auto;font:600 11px var(--mono);border:1px solid var(--line);border-radius:10px;padding:2px 8px;color:var(--green)}
.note-go,.note-wait,.note-skip,.note-bad{font-size:13px;margin:8px 0;padding:6px 10px;border-radius:6px}.note-go{background:#1d2a1f;color:#cfeec1}
.note-wait{background:#2c2618;color:#f2cf8c}.note-skip{background:#262626;color:#a8a8a8}.note-bad{background:#3a1c1c;color:#ffc9c0}
.done{font-size:12px;color:var(--soft);display:inline-flex;gap:5px;align-items:center;cursor:pointer}article.is-done,article.skip{opacity:.5}
.meta,.files{color:var(--soft);font-size:13px;margin:6px 0}.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:8px 0}
figure{margin:0}img{width:100%;display:block;border-radius:6px;background:#000}figcaption{font-size:11px;color:var(--muted);margin-top:4px}
audio{width:100%}a{color:var(--green)}code{font:12px var(--mono);overflow-wrap:anywhere}
.copy{border:1px solid var(--line);border-radius:8px;margin:8px 0;overflow:hidden}.copy-head{display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#1f241f}
pre{margin:0;padding:10px;white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.5 var(--mono);max-height:300px;overflow:auto}
button{border:1px solid var(--line);background:#2a3029;color:var(--ink);border-radius:6px;padding:3px 10px;cursor:pointer;font:12px var(--sans)}
"""

JS = """
function copyText(t,b){const ok=()=>{const o=b.textContent;b.textContent='Copied';setTimeout(()=>b.textContent=o,1200)};
 if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,()=>fb(t,ok))}else fb(t,ok)}
function fb(t,ok){const a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}finally{a.remove()}}
const KEY=__KEY__,BUDGET=__BUDGET__,PLAN=__PLAN__;function ld(){try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){return {}}}
function sv(d){try{localStorage.setItem(KEY,JSON.stringify(d))}catch(e){}}
function paint(){const d=ld();let used=0;document.querySelectorAll('input[data-done]').forEach(i=>{i.checked=!!d[i.dataset.done];if(i.checked)used+=+i.dataset.sec;i.closest('article').classList.toggle('is-done',i.checked)});
 const el=document.getElementById('budget');if(el)el.textContent=BUDGET===null?`Seconds ticked: ${used} of ${PLAN} planned (first passes only; add your retries)`:
 `Seconds ticked: ${used} of ${PLAN} planned; the allowance is ${BUDGET} s, so ${BUDGET-used} s are left (first passes only; add your retries)`}
document.addEventListener('change',e=>{const i=e.target.closest('input[data-done]');if(!i)return;const d=ld();d[i.dataset.done]=i.checked;sv(d);paint()});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.copy)copyText(document.getElementById(b.dataset.copy).textContent,b);if(b.dataset.copyText)copyText(b.dataset.copyText,b)});
document.addEventListener('DOMContentLoaded',paint);
"""


def die(msg):
    print(f"build_web_pack: {msg}", file=sys.stderr); sys.exit(1)


def esc(t):
    return html.escape(str(t if t is not None else ""), quote=True)


def slug(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", str(t or "").lower().replace("'", ""))).strip("-")


def put(src, dst):
    tmp = dst.with_name(dst.name + ".part"); shutil.copyfile(src, tmp); tmp.replace(dst)


def put_text(dst, text):
    tmp = dst.with_name(dst.name + ".part"); tmp.write_text(text, encoding="utf-8"); tmp.replace(dst)


def audio_facts(path):
    """(duration in s, peak in dBFS) of an audio file, by ffprobe and ffmpeg's volumedetect."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    try: dur = float(r.stdout.strip())
    except ValueError: die(f"ffprobe could not read {path}")
    v = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", v.stderr)
    peak = -140.0 if not m or m.group(1) == "-inf" else float(m.group(1))
    return dur, peak


def read_job(f):
    try: return json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e: die(f"{f}: not JSON ({e})")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


UNTRIED = ("seedance-elements", "seedance-start-end")


def plan_jobs(plan, root):
    """the Seedance rows of a shot-inputs.json take plan (film-motion's schema) -> job dicts shaped like the kit's."""
    try: data = json.loads(plan.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: die(f"--plan: {e}")
    rows = data if isinstance(data, list) else (data.get("shots") or [])
    jobs = []
    for row in rows:
        t = row.get("take") or {}
        if str(t.get("supplier", "")).lower() != "seedance": continue
        rid = row.get("id") or die("--plan: a Seedance row has no id")
        inp = t.get("inputs")
        if not isinstance(inp, dict): die(f"--plan: {rid}: take.inputs must be an object (still, references, stem)")
        approach = str(t.get("approach") or "")
        if approach in UNTRIED:
            die(f"--plan: {rid}: {approach} is untested (Nov 2026); write its one-clip trial job by hand (references/untested.md)")
        if approach != "seedance-reference": die(f"--plan: {rid}: approach {approach!r} is not seedance-reference")
        first, refs, window = inp.get("still") or row.get("still"), list(inp.get("references") or []), inp.get("stem")
        if not first: die(f"--plan: {rid}: take.inputs.still (the first frame) is empty")
        if len(refs) > 1:
            die(f"--plan: {rid}: {len(refs)} references is the untested elements approach; write a one-clip trial by hand (references/untested.md)")
        if not window and not t.get("silent"):
            die(f"--plan: {rid}: no take.inputs.stem (the vocal window); cut it with cut_window.py, or set take.silent true")
        if not t.get("promptFile"): die(f"--plan: {rid}: take.promptFile is empty: Claude writes the prompt before the pack")
        pf = root / t["promptFile"]
        if not pf.is_file(): die(f"--plan: {rid}: no prompt file {pf}")
        sec = t.get("secondsPerOutput")
        if sec in (None, ""): die(f"--plan: {rid}: take.secondsPerOutput is empty")
        job = dict(id=rid, title=row.get("title") or "", prompt=pf.read_text(encoding="utf-8"),
                   duration=sec, resolution=t.get("resolution") or "720p", aspect_ratio=t.get("aspectRatio") or "16:9",
                   audio=[window] if window else [], generate_audio=bool(window), _take=t, _row=row)
        if refs:
            job.update(images=[first, refs[0]], mode="reference")
        else:                                             # no face sheet: image-to-video from the first frame
            job.update(images=[], first_frame=first, mode="image")
        jobs.append(job)
    if not jobs: die(f"--plan: no row of {plan} has take.supplier \"seedance\"")
    return jobs


def book_root(jobs):
    """the kit's book folder: the nearest folder above JOBS_DIR holding book.json (or book.yaml / book.yml), else two
    folders above JOBS_DIR (the kit's default build/jobs/ layout)."""
    here = jobs.resolve()
    for d in here.parents:
        if any((d / n).is_file() for n in ("book.json", "book.yaml", "book.yml")): return d
    return here.parent.parent


def plan_root(plan):
    """the project root: the folder holding project.json at or above the plan, else the plan's folder."""
    here = plan.resolve().parent
    for d in (here, *here.parents):
        if (d / "project.json").is_file(): return d
    return here


def load_job(job, root):
    """a job -> its inputs with their roles and every problem found."""
    f = Path(f"{job.get('id', 'job')}.json")
    for k in ("id", "prompt", "duration", "resolution", "aspect_ratio"):
        if job.get(k) in (None, ""): die(f"{f.name}: the job has no \"{k}\"")
    imgs = list(job.get("images") or [])
    if imgs and job.get("image_roles"):                  # a hand-written trial job: one role per image, in upload order
        roles = [str(r) for r in job["image_roles"]]
        if len(roles) != len(imgs): die(f"{f.name}: image_roles has {len(roles)} names for {len(imgs)} images")
    elif imgs:
        roles = ["first frame", "face sheet", "last frame"][:len(imgs)]
        if len(imgs) > 3: die(f"{f.name}: at most three images (first frame, reference sheet, last frame) unless image_roles names each; it has {len(imgs)}")
    else:
        imgs = [x for x in (job.get("first_frame"), job.get("last_frame")) if x]
        roles = ["first frame", "last frame"][:len(imgs)]
    if not imgs: die(f"{f.name}: the job names no first frame (images or first_frame)")
    auds = list(job.get("audio") or [])
    if len(auds) > 1: die(f"{f.name}: one audio window per job; it has {len(auds)}")
    bad = []
    for rel in imgs + auds:
        if not (root / rel).is_file(): bad.append(f"missing file {rel} (under {root})")
    if auds and (root / auds[0]).is_file():
        dur, peak = audio_facts(root / auds[0])
        if abs(dur - float(job["duration"])) > 0.05: bad.append(f"the audio is {dur:.2f} s but the take is {job['duration']} s: they must be equal")
        if peak < -60: bad.append(f"the audio is silent (peak {peak:.1f} dB): check the stem and the line times")
        job["_audio"] = (round(dur, 2), round(peak, 1))
    refs = set(re.findall(r"@(Image|Audio)(\d)", job["prompt"]))
    has = ({("Image", str(i + 1)) for i in range(len(job.get("images") or []))} | {("Audio", str(i + 1)) for i in range(len(auds))})
    for r in sorted(refs - has): bad.append(f"the prompt names @{r[0]}{r[1]} but the job has no such input")
    for r in sorted(has - refs): bad.append(f"input @{r[0]}{r[1]} has no role in the prompt")
    if not float(job["duration"]).is_integer(): bad.append(f"the duration {job['duration']} is not a whole number of seconds")
    t = job.get("_take")
    if t is not None:                                      # a row of the take plan: still digest, price, ceiling
        want = str(t.get("stillSha256") or "").lower().removeprefix("sha256:")
        if want and imgs and (root / imgs[0]).is_file() and sha256(root / imgs[0]) != want:
            bad.append("the first frame on disk is not the still the prompt was written from (take.stillSha256): "
                       "look at the new still and rewrite the prompt")
        rate = t.get("rate") if isinstance(t.get("rate"), dict) else {}
        try:
            outs, tries = float(t.get("outputs", 1) or 0), float(t.get("outputs", 1) or 0) + float(t.get("retries", 0) or 0)
            amount = float(rate.get("amount") or 0)
            each = float(job["duration"]) * amount if rate.get("per", "second") == "second" else amount
            if amount > 0:
                job["_credits"], job["_full"], job["_unit"] = round(outs * each, 2), round(tries * each, 2), rate.get("unit", "credits")
                if t.get("ceiling") in (None, ""): bad.append("the row has no take.ceiling")
                elif job["_full"] > float(t["ceiling"]) + 1e-9:
                    bad.append(f"{job['_full']:g} {job['_unit']} at full retries is over the row's ceiling of {t['ceiling']}")
            elif t.get("rate") is not None and not isinstance(t.get("rate"), dict):
                bad.append("take.rate must be an object {amount, per, unit, read} (film-motion's schema)")
        except (TypeError, ValueError): bad.append("take.outputs, take.retries, take.rate.amount or take.ceiling is not a number")
    return job, list(zip(imgs, roles)), auds, bad


def package(job, o, root, notes):
    job, imgs, auds, bad = load_job(job, root); jid = str(job["id"]); note = notes.get(jid) or {}
    title = note.get("title") or job.get("title") or ""
    out = o.out / (jid + ("-" + slug(title) if slug(title) else "")); rel = out.name
    if bad and not o.force: die(f"{jid}: " + "; ".join(bad) + " (--force packages it anyway, with the problems on its card)")
    out.mkdir(parents=True, exist_ok=True)
    tag = lambda n: f"@Image{n}" if job.get("images") else ("the first frame" if n == 1 else "the last frame")
    files, lines = [], []
    for n, (src, role) in enumerate(imgs, 1):
        if not (root / src).is_file(): continue
        name = f"{n}-{slug(role) or 'image'}{Path(src).suffix.lower()}"; put(root / src, out / name)
        files.append(dict(kind="image", name=name, tag=tag(n), role=role)); lines.append(f"  {tag(n)} = {name} (the {role})")
    if auds and (root / auds[0]).is_file():
        ext = Path(auds[0]).suffix.lower() or ".wav"; wav = out / f"audio-{jid}{ext}"; put(root / auds[0], wav)
        mp3 = out / f"audio-{jid}.mp3"; part = out / f"audio-{jid}.part.mp3"
        if ext != ".mp3":
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-c:a", "libmp3lame", "-b:a", "320k", str(part)], capture_output=True, text=True)
            if r.returncode: die(f"{jid}: ffmpeg could not write the MP3: {r.stderr[:300]}")
            part.replace(mp3)
        files.append(dict(kind="audio", name=wav.name, mp3=mp3.name if ext != ".mp3" else None, tag="@Audio1", role="voice"))
        lines.append(f"  @Audio1 = {wav.name}" + (f" (or {mp3.name} if the site will not take WAV)" if ext != ".mp3" else "")
                     + f": exactly {job['duration']} s, the voice only")
    put_text(out / "prompt.txt", job["prompt"].rstrip("\n") + "\n")
    model = job.get("model_label") or (o.image_label if job.get("mode") == "image" else o.model_label)
    sound = "on" if job.get("generate_audio", bool(auds)) else "off"
    settings = [f"Job {jid}" + (f" · {title}" if title else ""), f"Model: {model}",
                f"Duration: {job['duration']} s · Resolution: {job['resolution']} · Aspect ratio: {job['aspect_ratio']} · Sound: {sound}",
                "Uploads, in this order" + (" (the prompt calls them by these names):" if job.get("images") else ":"), *lines,
                "Prompt: prompt.txt, pasted whole.", "Generate one take. Do not re-run a take without asking: a second take is a second charge."]
    if o.save_to: settings.append(f"Save the result in {o.save_to} (any name; for example {jid}-take-1.mp4).")
    put_text(out / "settings.txt", "\n".join(settings) + "\n")
    return dict(id=jid, title=title, job=job, dir=out, rel=rel, files=files, model=model, sound=sound, bad=bad,
                note=note.get("note", ""), state=note.get("state", "go" if note.get("note") else ""))


def card(p, o):
    j, jid = p["job"], p["id"]; skip = p["state"] == "skip"; key = f"{jid}-{o.round}" if o.round else jid
    figs = "".join(f'<figure><img src="{esc(p["rel"] + "/" + f["name"])}" alt="{esc(f["role"])}"><figcaption>{esc(f["tag"])} · {esc(f["role"])} · '
                   f'<a href="{esc(p["rel"] + "/" + f["name"])}" target="_blank">open</a></figcaption></figure>' for f in p["files"] if f["kind"] == "image")
    aud = next((f for f in p["files"] if f["kind"] == "audio"), None); a = ""
    if aud:
        dur, peak = j.get("_audio", (j["duration"], None))
        a = (f'<p class="label">@Audio1 · the voice, {dur} s' + (f' · peak {peak} dB' if peak is not None else "") + "</p>"
             f'<audio controls preload="none" src="{esc(p["rel"] + "/" + aud["name"])}"></audio>')
    links = "".join(f' · <a href="{esc(p["rel"] + "/" + n)}" download>{esc(lab)}</a>' for n, lab in
                    ([(aud["name"], aud["name"].rsplit(".", 1)[1].upper())] + ([(aud["mp3"], "MP3")] if aud["mp3"] else []) if aud else []))
    return (f'<article id="{esc(jid)}" class="{"skip" if skip else ""}"><header><span class="num">{esc(jid)}</span><h2>{esc(p["title"])}</h2>'
            f'<span class="pill">{j["duration"]} s{" · " + esc(o.round) if o.round else ""}{" · not needed" if skip else ""}</span>'
            + ("" if skip else f'<label class="done"><input type="checkbox" data-done="{esc(key)}" data-sec="{j["duration"]}"> done</label>') + "</header>"
            + (f'<p class="note-{esc(p["state"] or "go")}">{esc(p["note"])}</p>' if p["note"] else "")
            + "".join(f'<p class="note-bad">Check failed: {esc(b)}</p>' for b in p["bad"])
            + f'<p class="meta">{esc(p["model"])} · {j["duration"]} s · {esc(j["resolution"])} · {esc(j["aspect_ratio"])} · sound {p["sound"]}</p>'
            f'<div class="figs">{figs}</div>{a}'
            f'<p class="files">Files: <code>{esc(p["dir"])}</code> <button data-copy-text="{esc(p["dir"])}">Copy folder</button>{links}</p>'
            f'<div class="copy"><div class="copy-head"><span class="label">Prompt</span><button data-copy="p-{esc(jid)}">Copy</button></div>'
            f'<pre id="p-{esc(jid)}">{esc(j["prompt"])}</pre></div></article>')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", type=Path, nargs="?", help="a folder of job files (<id>.json), such as 09-takes/seedance/out/build/jobs; leave it out with --plan")
    ap.add_argument("--plan", type=Path, help="the take plan, 06-production/shot-inputs.json: build the jobs from the rows whose take.supplier is seedance")
    ap.add_argument("--generate-now", type=Path, help="with --plan: merge the Seedance clips into this generate-now JSON, 09-takes/generate-now.json (film-flow's shape, {\"clips\": [...]}), keeping other suppliers' clips")
    ap.add_argument("--out", type=Path, required=True, help="the pack folder to write, 09-takes/seedance/out/web-rNN (created; nothing else is written except the --generate-now file)")
    ap.add_argument("--root", type=Path, help="the folder the jobs' paths are relative to (default: the nearest folder above JOBS_DIR holding book.json, else two folders above JOBS_DIR; with --plan, the folder holding project.json, else the plan's folder)")
    ap.add_argument("--ids", nargs="+", help="only these jobs, in this order (default: every job file, by name)")
    ap.add_argument("--round", default="", help="a round tag such as r4: done ticks are keyed <id>-<round>, so ticks from an earlier round do not carry over")
    ap.add_argument("--budget", type=float, help="free seconds available on the site, shown against the seconds ticked")
    ap.add_argument("--notes", type=Path, help="a JSON file of per-job notes, kept as 09-takes/seedance/notes-rNN.json: {id: {note, state: go|wait|skip, title}}")
    ap.add_argument("--title", default="Reference-mode takes, by hand", help="the page's heading")
    ap.add_argument("--lead", default="", help="one paragraph under the heading: what these takes are and what is new this round")
    ap.add_argument("--save-to", default="", help="where the person should save the downloads, as text for the page (09-takes/seedance/out/raw/ in a film)")
    ap.add_argument("--model-label", default="Seedance 2.5, reference (omni) mode", help="the model and mode as the site names them")
    ap.add_argument("--image-label", default="Seedance 2.5, image-to-video from a first frame",
                    help="the same for a job whose mode is \"image\" (a first frame and no reference sheet)")
    ap.add_argument("--force", action="store_true", help="package jobs whose checks fail, with the problems shown on their cards")
    o = ap.parse_args(argv)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool): die(f"{tool} is not on PATH")
    if bool(o.jobs) == bool(o.plan): die("give either a JOBS_DIR or --plan, not both and not neither")
    if o.generate_now and not o.plan: die("--generate-now needs --plan")
    if o.plan:
        if not o.plan.is_file(): die(f"no such file: {o.plan}")
        root = (o.root or plan_root(o.plan)).resolve()
    else:
        if not o.jobs.is_dir(): die(f"no such folder: {o.jobs}")
        root = (o.root or book_root(o.jobs)).resolve()
    o.out = o.out.resolve()
    notes = {}
    if o.notes:
        try: notes = json.loads(o.notes.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e: die(f"--notes: {e}")
        for k, v in notes.items():
            if isinstance(v, str): notes[k] = {"note": v}
            if notes[k].get("state", "go") not in ("go", "wait", "skip"): die(f"--notes: {k}: state must be go, wait or skip")
    if o.plan:
        found = {str(j["id"]): j for j in plan_jobs(o.plan, root)}
        for i in o.ids or []:
            if i not in found: die(f"--ids: {i} is not a Seedance row of {o.plan}")
        jobs = [found[i] for i in o.ids] if o.ids else list(found.values())
    else:
        files = [o.jobs / f"{i}.json" for i in o.ids] if o.ids else sorted(o.jobs.glob("*.json"))
        for f in files:
            if not f.is_file(): die(f"no job file {f}")
        if not files: die(f"no job files in {o.jobs}")
        jobs = [read_job(f) for f in files]
    if not o.force:                                       # every check before the first file is written
        bad = [f"{job['id']}: " + "; ".join(b) for job, _, _, b in (load_job(dict(j), root) for j in jobs) if b]
        if bad: die("\n  ".join(["nothing written:"] + bad) + "\n(--force packages them anyway, with the problems on their cards)")
    o.out.mkdir(parents=True, exist_ok=True)
    packs = [package(dict(j), o, root, notes) for j in jobs]
    if len({p["id"] for p in packs}) != len(packs): die("two job files have the same id")
    plan = sum(p["job"]["duration"] for p in packs if p["state"] != "skip")
    names = "@Image1 the first frame, @Image2 the reference sheet" + (", then @Audio1 the voice clip (WAV, or the MP3 if WAV is refused)"
                                                                      if any(f["kind"] == "audio" for p in packs for f in p["files"]) else "")
    howto = ("<div class='howto'><p class='label'>For each card</p><ol>"
             f"<li>Open the model on the card (<b>{esc(o.model_label)}</b>): the mode that takes <b>reference images and audio</b>.</li>"
             f"<li>Upload in the order on the card: {esc(names)}. The files in each folder are numbered in that order.</li>"
             "<li>Set the duration, resolution, aspect ratio and sound as on the card. If the site names the uploads differently from "
             "@Image1, @Image2 and @Audio1, keep the order and use the site's names in the prompt.</li>"
             "<li>Paste the whole prompt. Generate <b>one</b> take. Check that the lips move on the words and nowhere else, then tick <b>done</b>.</li>"
             + (f"<li>Download into <code>{esc(o.save_to)}</code> under any name.</li>" if o.save_to else "<li>Download the take under any name.</li>")
             + "</ol><p class='budget' id='budget'></p></div>")
    js = JS.replace("__KEY__", json.dumps("web-pack-done:" + slug(o.title))).replace("__BUDGET__", "null" if o.budget is None else json.dumps(o.budget)) \
           .replace("__PLAN__", json.dumps(plan))
    page = ("<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{esc(o.title)}</title><style>{CSS}</style></head><body><main><p class='label'>Takes to run by hand</p>"
            f"<h1>{esc(o.title)}</h1>" + (f"<p class='lead'>{esc(o.lead)}</p>" if o.lead else "")
            + f"{howto}<div class='grid'>{''.join(card(p, o) for p in packs)}</div></main><script>{js}</script></body></html>\n")
    put_text(o.out / "index.html", page)
    nbad = sum(bool(p["bad"]) for p in packs)
    print(f"{len(packs)} jobs packaged, {plan} s to run" + (f" of a {o.budget:g} s allowance" if o.budget is not None else "")
          + (f"; {nbad} with failed checks" if nbad else "") + f" -> {o.out / 'index.html'}")
    if o.budget is not None and plan > o.budget: print(f"warning: the plan ({plan} s) is over the allowance ({o.budget:g} s): the rest is paid", file=sys.stderr)
    priced = [p for p in packs if "_credits" in p["job"] and p["state"] != "skip"]
    if priced:
        units = sorted({p["job"]["_unit"] for p in priced})
        print(f"take plan: {sum(p['job']['_credits'] for p in priced):g} first pass, {sum(p['job']['_full'] for p in priced):g} "
              f"with all retries ({'/'.join(units)}) for {len(priced)} priced rows; spend only on the director's C7 yes")
    if o.generate_now: write_generate_now(o.generate_now, packs, root)


GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}


def write_generate_now(path, packs, root):
    """merge the Seedance clips into the generate-now list film-flow writes ({"clips": [...]}); other clips are kept."""
    data = {"clips": []}
    if path.is_file():
        try: data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e: die(f"--generate-now: {path} is not JSON ({e}); nothing written")
        if isinstance(data, list): data = {"clips": data}
    keep = [c for c in data.get("clips", []) if str(c.get("supplier", "")).lower() != "seedance"]
    clips, held = [], []
    for p in packs:
        j, t, row = p["job"], p["job"].get("_take") or {}, p["job"].get("_row") or {}
        if p["state"] == "skip": continue
        verdict = str(row.get("stillVerdict", t.get("stillVerdict", "GO"))).upper()
        if verdict not in GOOD_VERDICTS: held.append(p["id"]); continue
        first = (j.get("images") or [j.get("first_frame")])[0]
        on_disk = bool(first) and (root / first).is_file()
        clips.append(dict(id=p["id"], title=p["title"], supplier="seedance", model=t.get("model") or p["model"],
                          approach=t.get("approach", "seedance-reference"), paid=True, seconds=j["duration"],
                          outputs=t.get("outputs", 1), retries=t.get("retries", 0), credits=j.get("_credits"),
                          creditsWithRetries=j.get("_full"), unit=j.get("_unit"), ceiling=t.get("ceiling"),
                          first=first, firstSha256=sha256(root / first) if on_disk else None, firstOnDisk=on_disk,
                          prompt=j["prompt"], promptFile=t.get("promptFile"), pack=p["rel"], reason="no-take",
                          wait=p["state"] == "wait" or not on_disk, problems=p["bad"]))
    data["clips"] = keep + clips
    tmp = path.with_name(path.name + ".part"); tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); tmp.replace(path)
    print(f"generate-now: {len(clips)} Seedance clips written, {len(keep)} clips of other suppliers kept -> {path}"
          + (f"; held back for their still verdict: {', '.join(held)}" if held else ""))


if __name__ == "__main__":
    main()
