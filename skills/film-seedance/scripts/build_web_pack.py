#!/usr/bin/env python3
"""Build a local Seedance upload pack from --plan or a kit/manual jobs folder.

Run from the film root. See references/web-pack.md for schemas, checks and examples.
No upload, generation or approval happens here. Only runnable jobs enter the page and JSON.
Set --cashback to the ids funded by a confirmed cashback balance for this round.
Requires film-books beside film-seedance, ffmpeg and ffprobe.
"""
import argparse, hashlib, html, json, math, re, shutil, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True   # nothing is written outside --out and --generate-now, not even __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "film-books" / "scripts"))
import pagekit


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
GOOD_VERDICTS = {"GO", "PASS", "APPROVE", "APPROVED"}


def held(item):
    """Waiting, or marked failed, rejected, superseded, retired, replaced or REDO/FIX (pagekit.failed)."""
    return isinstance(item, dict) and (any(item.get(key) for key in ("wait", "stale", "problems")) or pagekit.failed(item))


def plan_jobs(plan, root, ids=None, notes=None):
    """the Seedance rows of a shot-inputs.json take plan (film-motion's schema) -> job dicts shaped like the kit's."""
    try: data = json.loads(plan.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e: die(f"--plan: {e}")
    rows = data if isinstance(data, list) else (data.get("shots") or [])
    jobs = []
    for row in rows:
        t = row.get("take") or {}
        if str(t.get("supplier", "")).lower() != "seedance": continue
        rid = row.get("id") or die("--plan: a Seedance row has no id")
        rid = str(rid)
        if ids and rid not in ids:
            continue
        if any(job["id"] == rid for job in jobs):
            die(f"--plan: repeated id {rid}")
        try:
            many = int(float(t.get("outputs", 1) or 1)) > 1
        except (TypeError, ValueError):
            die(f"--plan: {rid}: outputs must be a number")
        if many:   # one card is one job, one take, one approval
            die(f"--plan: {rid}: Seedance runs one take per job; plan a second job for a second take")
        # Keep a stub until --ids has been checked. A held row need not have inputs yet. Every stillVerdict given
        # (shot and take) must be GO: a GO on the row cannot hide a REDO on the take.
        vs = [str(v).upper() for v in (row.get("stillVerdict"), t.get("stillVerdict")) if v]
        verdict = next((v for v in vs if v not in GOOD_VERDICTS), vs[0] if vs else "")
        if ((notes or {}).get(rid, {}).get("state", "go") != "go"
                or held(row) or held(t) or held(row.get("still")) or verdict not in GOOD_VERDICTS or t.get("outputs") in (0, "0")):
            jobs.append(dict(id=rid, _held=True))
            continue
        if not str(t.get("model") or "").strip() or "<" in str(t.get("model")):
            die(f"--plan: {rid}: confirm the current model from the picker")
        if t.get("outputs") in ("", None):
            die(f"--plan: {rid}: specify take.outputs")
        inp = t.get("inputs")
        if not isinstance(inp, dict): die(f"--plan: {rid}: take.inputs must be an object (still, references, stem)")
        approach = str(t.get("approach") or "")
        if inp.get("endStill") and approach not in UNTRIED:
            die(f"--plan: {rid}: use a one-clip trial for an end still (references/untested.md)")
        if approach in UNTRIED:
            die(f"--plan: {rid}: {approach} is untested (Nov 2026); write its one-clip trial job by hand (references/untested.md)")
        if approach != "seedance-reference": die(f"--plan: {rid}: approach {approach!r} is not seedance-reference")
        first, refs, window = inp.get("still") or row.get("still"), list(inp.get("references") or []), inp.get("stem")
        if isinstance(first, dict): first = first.get("file")
        if not first: die(f"--plan: {rid}: take.inputs.still (the first frame) is empty")
        if len(refs) > 1:
            die(f"--plan: {rid}: {len(refs)} references is the untested elements approach; write a one-clip trial by hand (references/untested.md)")
        if window and not refs:
            die(f"--plan: {rid}: a vocal window needs the matching reference sheet in take.inputs.references")
        if not window and not t.get("silent"):
            die(f"--plan: {rid}: no take.inputs.stem (the vocal window); cut it with cut_window.py, or set take.silent true")
        if not t.get("promptFile"): die(f"--plan: {rid}: take.promptFile is empty: the lead writes the prompt before the pack")
        pf = root / t["promptFile"]
        if not pf.is_file(): die(f"--plan: {rid}: no prompt file {pf}")
        sec = t.get("secondsPerOutput")
        if sec in (None, ""): die(f"--plan: {rid}: take.secondsPerOutput is empty")
        job = dict(id=rid, title=row.get("title") or "", prompt=pf.read_text(encoding="utf-8"),
                   duration=sec, model_label=t.get("model"), resolution=t.get("resolution") or "720p", aspect_ratio=t.get("aspectRatio") or "16:9",
                   audio=[window] if window else [], generate_audio=bool(window), _take=t, _row=row)
        if refs:
            job.update(images=[first, refs[0]], mode="reference")
            if t.get("image_roles"): job["image_roles"] = t["image_roles"]   # e.g. ["first frame", "look sheet"]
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
    if not isinstance(job["prompt"], str) or not job["prompt"].strip():
        die(f"{f.name}: empty prompt")
    try:
        duration = float(job["duration"])
    except (ValueError, TypeError):
        die(f"{f.name}: duration must be a whole number of seconds")
    if not duration.is_integer() or duration <= 0:
        die(f"{f.name}: duration must be a positive whole number of seconds")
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
    if auds and (not job.get("images") or len(imgs) < 2 or job.get("mode") == "image"
                 or not job.get("generate_audio", True)):
        bad.append("a sung job needs reference mode with the matching sheet and sound on")
    for rel in imgs + auds:
        if not (root / rel).is_file() or not (root / rel).stat().st_size:
            bad.append(f"missing or empty file {rel} (under {root})")
    if auds and (root / auds[0]).is_file():
        dur, peak = audio_facts(root / auds[0])
        if abs(dur - float(job["duration"])) > 0.05: bad.append(f"the audio is {dur:.2f} s but the take is {job['duration']} s: they must be equal")
        if peak < -60: bad.append(f"the audio is silent (peak {peak:.1f} dB): check the stem and the line times")
        job["_audio"] = (round(dur, 2), round(peak, 1))
    refs = set(re.findall(r"@(Image|Audio)(\d+)", job["prompt"]))
    has = ({("Image", str(i + 1)) for i in range(len(job.get("images") or []))} | {("Audio", str(i + 1)) for i in range(len(auds))})
    for r in sorted(refs - has): bad.append(f"the prompt names @{r[0]}{r[1]} but the job has no such input")
    for r in sorted(has - refs): bad.append(f"input @{r[0]}{r[1]} has no role in the prompt")
    t = job.get("_take")
    if t is not None:                                      # a row of the take plan: still digest, price, ceiling
        want = str(t.get("stillSha256") or "").lower().removeprefix("sha256:")
        if not want: bad.append("take.stillSha256 is required to detect a stale prompt")
        if want and imgs and (root / imgs[0]).is_file() and sha256(root / imgs[0]) != want:
            bad.append("the first frame on disk is not the still the prompt was written from (take.stillSha256): "
                       "look at the new still and rewrite the prompt")
        rate = t.get("rate") if isinstance(t.get("rate"), dict) else {}
        try:
            outs, tries = float(t.get("outputs", 1) or 0), float(t.get("outputs", 1) or 0) + float(t.get("retries", 0) or 0)
            amount = float(rate.get("amount") or 0)
            each = float(job["duration"]) * amount if rate.get("per", "second") == "second" else amount
            if (not outs.is_integer() or outs < 1 or not tries.is_integer() or tries < outs
                    or not math.isfinite(amount) or amount < 0):
                bad.append("invalid outputs, retries or rate")
            if not rate or rate.get("amount") is None or not str(rate.get("read") or "").strip() or not str(rate.get("unit") or "").strip() or rate.get("per") not in ("second", "output"):
                bad.append("record the rate amount, per (second or output), unit and read date")
            if amount >= 0:
                job["_credits"], job["_full"], job["_unit"] = round(outs * each, 6), round(tries * each, 6), rate.get("unit", "credits")
                if t.get("ceiling") in (None, ""): bad.append("the row has no take.ceiling")
                elif not math.isfinite(float(t["ceiling"])) or tries * each > float(t["ceiling"]) + 1e-9:
                    bad.append(f"{job['_full']:g} {job['_unit']} at full retries is over the row's ceiling of {t['ceiling']}")
        except (TypeError, ValueError): bad.append("take.outputs, take.retries, take.rate.amount or take.ceiling is not a number")
    return job, list(zip(imgs, roles)), auds, bad


def cost_line(job):
    if "_credits" not in job:
        return ""
    take = job["_take"]
    rate = take["rate"]
    return (f'{take.get("outputs", 1)} planned · {job["_credits"]:g} {job["_unit"]} first pass · '
            f'{job["_full"]:g} with retries · ceiling {take["ceiling"]} {job["_unit"]} · '
            f'rate {rate["amount"]} per {rate["per"]}, read {rate["read"]}')


def package(checked, o, root, notes):
    job, imgs, auds, bad = checked
    jid = str(job["id"])
    note = notes.get(jid) or {}
    title = note.get("title") or job.get("title") or ""
    out = o.out / (jid + ("-" + slug(title) if slug(title) else "")); rel = out.name
    proj = (out.resolve().relative_to(root.resolve()).as_posix() if out.resolve().is_relative_to(root.resolve())
            else rel)   # what Copy path copies: project-relative (pagekit card contract)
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
    put_text(out / "prompt.txt", job["prompt"])
    model = job.get("model_label") or (o.image_label if job.get("mode") == "image" else o.model_label)
    sound = "on" if job.get("generate_audio", bool(auds)) else "off"
    settings = [f"Job {jid}" + (f" · {title}" if title else ""), f"Model: {model}",
                f"Duration: {job['duration']} s · Resolution: {job['resolution']} · Aspect ratio: {job['aspect_ratio']} · Sound: {sound}",
                "Uploads, in this order" + (" (the prompt calls them by these names):" if job.get("images") else ":"), *lines,
                "Prompt: prompt.txt, pasted whole.", "Generate one take. Do not re-run a take without asking: a second take is a second charge."]
    save = f"{jid}-{o.round or o.out.name}.mp4"
    if cost_line(job):
        settings.append(cost_line(job))
    # downloads keep the site's own name (film-project layout: out/raw is never renamed); the job name is a label
    settings.append(f"Save the download in {o.save_to or 'the download folder'} under the site's own name, and note it beside {save}.")
    put_text(out / "settings.txt", "\n".join(settings) + "\n")
    return dict(id=jid, title=title, job=job, dir=out, rel=rel, proj=proj, files=files, model=model, sound=sound, bad=bad,
                note=note.get("note", ""), save=save)


def card(p):
    job = p["job"]
    settings = (f'{p["model"]} · {job["duration"]} s · {job["resolution"]} · '
                f'{job["aspect_ratio"]} · sound {p["sound"]}')
    if cost_line(job):
        settings += " · " + cost_line(job)
    refs = []
    extra = [pagekit.copy_button(p["rel"], "Copy folder")]
    for f in p["files"]:
        src = f'{p["rel"]}/{f["name"]}'
        if f["kind"] == "image":
            refs.append(dict(src=src, label=src, copy=f'{p["proj"]}/{f["name"]}', use=f["role"], tag=f["tag"]))
        else:
            extra.append(f'<p>@Audio1 · <a href="{esc(src)}">{esc(f["name"])}</a>')
            if f.get("mp3"):
                extra.append(f' · <a href="{esc(p["rel"])}/{esc(f["mp3"])}">MP3 fallback</a>')
            extra.append(f'</p><audio controls preload="none" style="max-width:100%" src="{esc(src)}"></audio>')
    return pagekit.card(p["id"], p["title"], settings=settings, refs=refs, prompt=job["prompt"],
                        extra_html="".join(extra),
                        notes=[f"Keep the downloaded name; note it beside {p['save']}."] + ([p["note"]] if p["note"] else []))


def pack_page(o, packs, plan):
    instructions = [
        "Confirm the job, model, length and cost before each take. Check both balances before and after.",
        "Upload in card order. Match the site's input labels, check settings and paste the whole prompt.",
        "Generate one take. Check the words and the rests, download and tick done. Ask before a retry.",
    ]
    if o.save_to:
        instructions.append(f"Save in <code>{esc(o.save_to)}</code>.")
    body = pagekit.header(o.round or o.out.name, o.title, esc(o.lead), instructions if packs else [])
    if not packs:
        body += "<p>No takes are ready to run.</p>"
    else:
        body += pagekit.tick_bar()
        budget = f" · allowance {o.budget:g} s" if o.budget is not None else ""
        body += f'<p>{plan:g} s in plan{budget} · <span id="used"></span> s ticked</p>'
        body += "".join(card(p) for p in packs)
        seconds = [int(p["job"]["duration"]) for p in packs]
        body += """<script>
document.addEventListener('DOMContentLoaded', () => {
  const seconds = """ + json.dumps(seconds) + """;
  function update() {
    document.getElementById('used').textContent = [...document.querySelectorAll('input.done')]
      .reduce((sum, box, i) => sum + (box.checked ? seconds[i] : 0), 0);
  }
  document.addEventListener('change', update);
  document.getElementById('clearticks').addEventListener('click', update);
  update();
});
</script>"""
    return pagekit.page(o.title, body, store=f"seedance:{slug(o.title)}:{o.round or o.out.name}",
                        generated_by="film-seedance/scripts/build_web_pack.py")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", type=Path, nargs="?", help="a folder of job files (<id>.json), such as 09-takes/seedance/out/build/jobs; leave it out with --plan")
    ap.add_argument("--plan", type=Path, help="the take plan, 06-production/shot-inputs.json: build the jobs from the rows whose take.supplier is seedance")
    ap.add_argument("--generate-now", type=Path, help="with --plan: merge the Seedance clips into this generate-now JSON, 09-takes/generate-now.json (film-flow's shape, {\"clips\": [...]}), keeping other suppliers' clips")
    ap.add_argument("--out", type=Path, required=True, help="the pack folder to write, 09-takes/seedance/out/web-rNN (created; nothing else is written except the --generate-now file)")
    ap.add_argument("--root", type=Path, help="the folder the jobs' paths are relative to (default: the nearest folder above JOBS_DIR holding book.json, else two folders above JOBS_DIR; with --plan, the folder holding project.json, else the plan's folder)")
    ap.add_argument("--ids", nargs="+", help="only these jobs, in this order (default: every job file, by name)")
    ap.add_argument("--round", default="", help="a round tag such as r4: the page keeps its ticks per round (default: the output folder name), so ticks from an earlier round do not carry over")
    ap.add_argument("--budget", type=float, help="confirmed seconds available on the site, shown against the seconds ticked")
    ap.add_argument("--notes", type=Path, help="a JSON file of per-job notes, kept as 09-takes/seedance/notes-rNN.json: {id: {note, state: go|wait|skip, title}}")
    ap.add_argument("--title", default="Reference-mode takes, by hand", help="the page's heading")
    ap.add_argument("--lead", default="", help="one paragraph under the heading: what these takes are and what is new this round")
    ap.add_argument("--save-to", default="", help="where the person should save the downloads, as text for the page (09-takes/seedance/out/raw/ in a film)")
    ap.add_argument("--model-label", default="Seedance, reference (omni) mode", help="the model and mode as the site names them")
    ap.add_argument("--image-label", default="Seedance, image-to-video from a first frame",
                    help="the same for a job whose mode is \"image\" (a first frame and no reference sheet)")
    ap.add_argument("--force", action="store_true", help="log and omit failed checks instead of stopping")
    ap.add_argument("--cashback", nargs="+", default=[], metavar="ID", help="ids confirmed to use cashback only")
    o = ap.parse_args(argv)
    if o.budget is not None and (not math.isfinite(o.budget) or o.budget < 0):
        die("--budget must be finite and nonnegative")
    if o.save_to and (Path(o.save_to).is_absolute() or o.save_to.startswith("~")):
        die("--save-to must be relative to the project")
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
        found = {str(j["id"]): j for j in plan_jobs(o.plan, root, o.ids, notes)}
        for i in o.ids or []:
            if i not in found: die(f"--ids: {i} is not a Seedance row of {o.plan}")
        jobs = [found[i] for i in o.ids] if o.ids else list(found.values())
    else:
        files = [o.jobs / f"{i}.json" for i in o.ids] if o.ids else sorted(o.jobs.glob("*.json"))
        for f in files:
            if not f.is_file(): die(f"no job file {f}")
        if not files: die(f"no job files in {o.jobs}")
        jobs = [read_job(f) for f in files]
    ready, errors, seen = [], [], set()
    for job in jobs:
        jid = str(job.get("id", ""))
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", jid) or jid in seen:
            die(f"invalid or duplicate job id {jid!r}")
        seen.add(jid)
        if (job.get("_held") or held(job) or notes.get(jid, {}).get("state", "go") != "go"
                or str(job.get("stillVerdict", "GO")).upper() not in GOOD_VERDICTS):
            print(f"{jid}: held by plan, notes or verdict", file=sys.stderr)
            continue
        if job.get("resolution") != "720p" and not (job.get("resolution") == "1080p" and jid in o.cashback):
            errors.append(f"{jid}: use 720p or confirm cashback for this 1080p job")
            continue
        checked = load_job(job, root)
        if checked[3]:
            errors.append(f"{jid}: " + "; ".join(checked[3]))
            continue
        job["duration"] = int(float(job["duration"]))
        ready.append(checked)
    if errors:
        if not o.force:
            die("nothing written:\n" + "\n".join(errors))
        print("omitted:\n" + "\n".join(errors), file=sys.stderr)
    plan = sum(j["duration"] * int(float(j.get("_take", {}).get("outputs", 1))) for j, *_ in ready)
    if o.budget is not None and plan > o.budget:
        die(f"{plan:g} s exceeds the confirmed {o.budget:g} s allowance. Select fewer jobs.")
    if o.out.exists() and any(o.out.iterdir()):
        die("pack folder is not empty. Choose a new round to preserve the previous pack.")
    o.out.mkdir(parents=True, exist_ok=True)
    packs = [package(item, o, root, notes) for item in ready]
    put_text(o.out / "index.html", pack_page(o, packs, plan))
    print(f"{len(packs)} runnable jobs, {plan:g} seconds planned -> {o.out.name}/index.html")
    priced = [p["job"] for p in packs if "_credits" in p["job"]]
    for unit in sorted({j["_unit"] for j in priced}):
        group = [j for j in priced if j["_unit"] == unit]
        print(f"{unit}: {sum(j['_credits'] for j in group):g} first pass, "
              f"{sum(j['_full'] for j in group):g} with retries. Each job needs its own approval.")
    if o.generate_now: write_generate_now(o.generate_now, packs, root)


def write_generate_now(path, packs, root):
    """merge the Seedance clips into the generate-now list film-flow writes ({"clips": [...]}); other clips are kept."""
    data = {"clips": []}
    if path.is_file():
        try: data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e: die(f"--generate-now: {path} is not JSON ({e}); nothing written")
        if isinstance(data, list): data = {"clips": data}
    if not isinstance(data, dict) or "clips" not in data:
        die("--generate-now: expected a clips list")
    for group in ("clips", "waiting"):
        if group not in data:
            continue
        if not isinstance(data[group], list) or any(not isinstance(c, dict) for c in data[group]):
            die(f"--generate-now: invalid {group} list")
        data[group] = [c for c in data[group] if str(c.get("supplier", "")).lower() != "seedance"]
    keep = data["clips"]
    clips = []
    for p in packs:
        j = p["job"]
        t = j["_take"]
        first = (j.get("images") or [j.get("first_frame")])[0]
        on_disk = bool(first) and (root / first).is_file()
        clips.append(dict(id=p["id"], title=p["title"], supplier="seedance", model=t.get("model") or p["model"],
                          approach=t.get("approach", "seedance-reference"), paid=bool(j.get("_credits")), seconds=j["duration"],
                          outputs=t.get("outputs", 1), retries=t.get("retries", 0), credits=j.get("_credits"),
                          rate=t.get("rate"), creditsWithRetries=j.get("_full"), unit=j.get("_unit"), ceiling=t.get("ceiling"),
                          first=first, firstSha256=sha256(root / first) if on_disk else None, firstOnDisk=on_disk,
                          prompt=j["prompt"], promptFile=t.get("promptFile"), reason="no-take",
                          pack=p["proj"],
                          inputs=list((j.get("images") or [])[1:]),
                          wait=False, problems=[]))
    data["clips"] = keep + clips
    tmp = path.with_name(path.name + ".part"); tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); tmp.replace(path)
    print(f"generate-now: {len(clips)} Seedance clips, {len(keep)} other clips preserved")


if __name__ == "__main__":
    main()
