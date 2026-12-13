#!/usr/bin/env python3
"""Build the lip-sync pick page: each kept sung candidate with the master song cut at its measured lag, for the director to
keep or drop by eye and ear, frame by frame. Use a pre-screened list. Failed takes stay in the log.

  python3 build_lipsync_pick.py TAKES.json --out 09-takes/pages/lipsync-pick.html \
      --media 09-takes/seedance/out/pick [--words WORDS.json] [--title "Lip-sync pick"] [--key film-lipsync-r01]

TAKES.json is the lip-sync takes file of film-conform (scripts/lipsync_timeline.py, references/lipsync-timeline.md):
master, fps (film), and per take: take, shot, file, w0, lag (or start), optional slot [film frames], and these
optional fields shown on the card: r (the sync correlation), section, action (what the shot shows), verdict and
reason (an earlier review's call, shown as a hint, never as a decision), usedSeconds (how much of the take the
current cut uses). Paths are relative to the project root (--root, default the current folder).

Each take gets a preview (written once into --media, never overwritten): its own picture (stream copy) with the
master audio from master time w0 - lag + take time, so a correct lag puts the mouth on the words. Under each video:
a live counter in take frames (the take's own rate; the preview is a stream copy, so its frame N is the take's frame
N) and in film frames (round(fps x (w0 - lag)) + ceil(N x fps / takeFps), the same rule as the lip-sync timeline);
step buttons -5 -1 +1 +5 and the keys , and . (Shift for five) when the video has focus; Set IN / Set OUT into
number fields (whole frames only; OUT is exclusive); Play IN to OUT loops that range with sound; a filmstrip of
every 3rd frame with its take frame number burned in, click a tile to seek. Keep / Drop, a sync call (right, mouth
early, mouth late) and a note per take are kept in the browser (localStorage, --key); "Copy picks" gives the JSON.
Nothing autoplays. The page says, in its header, how much of the singing the current cut uses (from usedSeconds).

--words: word timings in master seconds, [{"word": ..., "start": s}] or a {"words": [...]} file; "start_s" is also
read. Tokens that carry their own spaces (Suno's alignment) are joined as they are; plain words are joined with
spaces. Needs ffmpeg, ffprobe and fc-match (a monospace font for the frame numbers). Standard library only.
"""
import argparse
import html
import json
import os
import subprocess
import sys
sys.dont_write_bytecode = True   # importing pagekit must not leave __pycache__ in the skill folder
from pathlib import Path

import pagekit as K

ROOT = Path(".").resolve()
MEDIA = None
TW, TH, EVERY = 192, 108, 3          # filmstrip tile size in px, and every 3rd frame


def preview(src, master, off, dur):
    out = MEDIA / (Path(src).stem + "-master.mp4")
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part.mp4")
        a = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(ROOT / src)]
        if off >= 0:
            a += ["-ss", f"{off:.3f}", "-t", f"{dur:.3f}", "-i", str(ROOT / master)]
        else:                       # the take starts before the song: pad the head with silence
            a += ["-t", f"{dur + off:.3f}", "-i", str(ROOT / master)]
        a += ["-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
        if off < 0:
            a += ["-af", f"adelay={round(-off * 1000)}:all=1"]
        subprocess.run(a + ["-shortest", "-movflags", "+faststart", str(tmp)], check=True)
        tmp.rename(out)
    return out


def font():
    try:
        return subprocess.run(["fc-match", "-f", "%{file}", "monospace:bold"], capture_output=True,
                              text=True).stdout.strip()
    except FileNotFoundError:
        return ""


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                          "stream=r_frame_rate,nb_read_frames", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")
    num, den = out[0].split("/")
    return int(num) / int(den), int(out[1])


def seconds(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(f)], capture_output=True, text=True, check=True).stdout.strip())


def strip(f, n, fontfile):
    out = MEDIA / "strips" / (Path(f).stem.replace("-master", "") + "-every3.jpg")
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.stem + ".part.jpg")
        k = -(-n // EVERY)
        ff = f"fontfile={fontfile}:" if fontfile else ""
        vf = (f"select='not(mod(n\\,{EVERY}))',scale={TW}:{TH},drawtext={ff}text='%{{eif\\:n*{EVERY}\\:d}}'"
              f":x=4:y=h-th-4:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=3,tile={k}x1")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(f), "-vf", vf, "-fps_mode",
                        "passthrough", "-frames:v", "1", "-q:v", "4", str(tmp)], check=True)
        tmp.rename(out)
    return out


def load_words(path):
    if not path:
        return []
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = d.get("words", d) if isinstance(d, dict) else d
    return [(str(w.get("word", "")), float(w.get("start", w.get("start_s", 0)))) for w in rows]


def main():
    global ROOT, MEDIA
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("takes", help="the lip-sync takes file (film-conform references/lipsync-timeline.md)")
    ap.add_argument("--out", required=True, help="the page to write (rewritten on every run)")
    ap.add_argument("--media", required=True, help="folder for the previews and filmstrips (written once each)")
    ap.add_argument("--words", help="word timings in master seconds (optional)")
    ap.add_argument("--title", default="Lip-sync pick")
    ap.add_argument("--key", default="film-lipsync-pick", help="the browser storage key (one per round)")
    ap.add_argument("--root", help="project root the paths are relative to (default: the current folder)")
    ap.add_argument("--dry-run", "--check", action="store_true", help="list the takes and their offsets, write nothing")
    args = ap.parse_args()
    ROOT = Path(args.root or os.environ.get("FILM_ROOT") or ".").resolve()
    MEDIA = (ROOT / args.media).resolve()
    out_page = (ROOT / args.out).resolve()
    spec = json.loads(Path(args.takes).read_text(encoding="utf-8"))
    FPS = int(spec.get("fps", 30))
    master = spec["master"]
    if not (ROOT / master).is_file():
        sys.exit("missing master song")
    spec["takes"] = [t for t in spec["takes"] if not K.failed(t) and
                     str(t.get("verdict", "")).lower() not in {"not judged", "unreviewed", "pending"}]
    if not spec["takes"]:
        sys.exit("no kept candidates")
    if len({t["take"] for t in spec["takes"]}) != len(spec["takes"]):
        sys.exit("duplicate take id")
    toks = load_words(args.words)
    spaced = any(w != w.strip() for w, _ in toks)

    def sung(t0, t1):
        ws = [w for w, s in toks if t0 <= s < t1]
        text = "".join(ws) if spaced else " ".join(ws)
        return " / ".join(x.strip() for x in text.split("\n") if x.strip()).lstrip(" ,.!)\"'/")

    def rel(p):
        return os.path.relpath(p, out_page.parent).replace(os.sep, "/")

    fontfile = "" if args.dry_run else font()
    cards = []
    for t in spec["takes"]:
        f = t["file"]
        if not (ROOT / f).exists():
            sys.exit(f"{f} is missing under {ROOT}")
        if "start" in t:
            off = float(t["start"]) / FPS
            w0, lag = off, 0.0
        else:
            w0, lag = float(t["w0"]), float(t["lag"])
            off = w0 - lag
        dur = float(t.get("seconds") or seconds(ROOT / f))
        slot = t.get("slot") or [round(off * FPS), round((off + dur) * FPS)]
        a, b = slot[0] / FPS - off, slot[1] / FPS - off
        if args.dry_run:
            print(f"  {t['take']:<22} master {off:8.3f} s + take time, slot take {a:.2f}-{b:.2f} s of {dur:.2f} s")
            continue
        pv = preview(f, master, off, dur)
        tfps, nfr = probe(pv)
        cards.append(dict(id=t["take"], shot=t.get("shot", ""), file=rel(pv), fps=tfps, n=nfr,
                          strip=rel(strip(pv, nfr, fontfile)), sec=t.get("section") or "Takes", lag=lag,
                          r=t.get("r"), w0=w0, off=round(off, 3), a=round(a, 2), b=round(b, 2), dur=dur,
                          start=slot[0], end=slot[1], words=(sung(off, off + dur) if toks else "") or "(no words)",
                          action=t.get("action", ""), verdict=t.get("verdict"), reason=t.get("reason", ""),
                          default=t.get("recommend", "keep"), used=t.get("usedSeconds")))
    if args.dry_run:
        print(f"dry run: {len(spec['takes'])} takes, nothing written")
        return
    cards.sort(key=lambda c: (c["start"], c["id"]))
    tot = sum(c["dur"] for c in cards)
    used = [c["used"] for c in cards if c["used"] is not None]
    used_line = f" The current cut uses {sum(used):.1f} s of these." if used else ""
    sections = list(dict.fromkeys(c["sec"] for c in cards))
    cards.sort(key=lambda c: (sections.index(c["sec"]), c["start"], c["id"]))
    css = """header{padding:18px;border-bottom:3px solid #c0264a;position:sticky;top:0;background:var(--bg);z-index:2}h1{margin:0 0 4px;font-size:21px}
h2{font-size:18px;margin:26px 0 6px}.meta{color:var(--mute);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--line);border-radius:10px;padding:12px;margin:12px 0;
display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:14px}.card.keep{border-left-color:var(--ok)}.card.drop{border-left-color:var(--bad);opacity:.7}
video{width:100%;border-radius:6px;background:#000;display:block;aspect-ratio:16/9}h3{margin:0 0 4px;font-size:17px}
.words{background:var(--chip);border-radius:6px;padding:6px 8px;margin:6px 0;font-size:14px}
button{font:inherit;font-size:14px;padding:5px 12px;border-radius:7px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0}.k.on{background:var(--ok);color:#fff;border-color:var(--ok)}
.d.on{background:var(--bad);color:#fff;border-color:var(--bad)}textarea{width:100%;font:inherit;font-size:14px;min-height:54px;border-radius:7px;
border:1px solid var(--line);background:var(--bg);color:var(--ink);padding:6px}.meter{position:relative;height:10px;background:var(--line);border-radius:5px;margin:6px 0}
.meter i{position:absolute;top:0;bottom:0;background:#c0264a;border-radius:5px;opacity:.8}.meter b{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--ink)}
.sy.on{background:#3a5bd9;color:#fff;border-color:#3a5bd9}#sum{font-weight:600}
.vid{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:14px}.card{display:block}
.fc{font:600 15px/1.4 ui-monospace,monospace;background:var(--chip);border-radius:6px;padding:5px 8px;margin:6px 0}
.fc span{color:var(--mute);font-weight:400}.st button{min-width:44px;padding:5px 8px;font-family:ui-monospace,monospace}
.io input{width:74px;font:inherit;font-size:14px;padding:4px 6px;border-radius:6px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.io .ff{color:var(--mute);font-size:13px;min-width:74px}.io .g{display:inline-flex;gap:6px;align-items:center;white-space:nowrap}.lp.on{background:#c0264a;color:#fff;border-color:#c0264a}
.meter u{position:absolute;top:-5px;bottom:-5px;width:3px;background:#1d7a46}.meter u.o{background:#b3261e}
.strip{overflow-x:auto;margin:8px 0 2px;border-radius:6px;border:1px solid var(--line);background:#000}
.sw{position:relative;height:108px;background-repeat:no-repeat;cursor:pointer}
.sw .cur{position:absolute;top:0;bottom:0;width:192px;outline:3px solid #ffd400;outline-offset:-3px;pointer-events:none}
.sw .rng{position:absolute;top:0;bottom:0;background:rgba(29,122,70,.28);border-left:3px solid #4cc47f;border-right:3px solid #ff6b60;pointer-events:none}
video:focus{outline:3px solid #3a5bd9}.keys{font-size:12px}
@media (max-width:760px){.vid{grid-template-columns:1fr}header{position:static}}"""
    H = [
         f"<header><h1>{html.escape(args.title)}: {len(cards)} sung takes, {tot:.0f} s of singing</h1><div class=meta>Each take "
         "plays with the master song, moved by the lag measured on that take, so her mouth should land on the words. "
         "If it looks early or late, say so with the sync buttons. Frames: step with -1/+1 (or , and .), mark the "
         "part to use with Set IN and Set OUT, and loop it with Play IN to OUT. "
         "<b>Keep</b> or <b>Drop</b> each take and add a note (which words, which seconds). The red band is the part of "
         "the take that sits in its shot's own slot. Nothing plays by itself." + used_line + "</div>"
         "<div class=row><span id=sum></span><button id=copy>Copy picks</button><span class=meta id=cm></span></div>"
         "</header>"]
    sec = None
    for c in cards:
        if c["sec"] != sec:
            sec = c["sec"]
            n = sum(1 for x in cards if x["sec"] == sec)
            H.append(f"<h2>{html.escape(sec)} <span class=meta>({n} take{'s' if n > 1 else ''})</span></h2>")
        a, b = max(0, c["a"]), min(c["dur"], c["b"])
        left, width = 100 * a / c["dur"], max(0, 100 * (b - a) / c["dur"])
        mm, ss = divmod(c["start"] / FPS, 60)
        default = "drop" if c["default"] == "drop" else "keep"
        H.append(
            f"<div class=card id='{html.escape(c['id'])}' data-default='{default}' data-fps={c['fps']:g} data-n={c['n']} data-off={c['off']}><div class=vid><div>"
            f"<video preload=metadata playsinline tabindex=0 "
            f"src='{html.escape(c['file'])}' controls></video>"
            f"<div class=fc>take <b class=tf>0</b> / {c['n'] - 1} <span>({c['fps']:g} fps)</span> · film <b class=ff0>"
            f"{round(c['off'] * FPS)}</b> <span>({FPS} fps)</span> · <span class=tc></span></div>"
            f"<div class='row st'><button data-d=-5>-5</button><button data-d=-1>-1</button><button data-d=1>+1</button>"
            f"<button data-d=5>+5</button><span class='meta keys'>keys , and . (Shift: 5) when the video has focus</span></div>"
            f"<div class='row io'><span class=g><button class=si>Set IN</button><input class=in type=number step=1 min=0 "
            f"max={c['n']} placeholder=IN aria-label='IN take frame'><span class=ff></span></span><span class=g><button "
            f"class=so>Set OUT</button><input class=out type=number step=1 min=0 max={c['n']} placeholder=OUT "
            f"aria-label='OUT take frame'><span class=ff></span></span>"
            f"<button class=lp>Play IN to OUT</button></div>"
            f"<div class=meter title='the shot slot in this take'><i "
            f"style='left:{left:.1f}%;width:{width:.1f}%'></i><u class=i hidden></u><u class=o hidden></u>"
            f"<b style='left:0'></b></div><div class=meta>Slot {html.escape(str(c['shot']))} "
            f"at {int(mm)}:{ss:04.1f} (frames {c['start']}-{c['end']}) is take {a:.1f}-{b:.1f} s of {c['dur']:.1f} s. "
            f"Measured lag {c['lag']:+.2f} s" + (f" (r {c['r']:.2f})" if c['r'] is not None else "") +
            f". The lag is a starting point, not a verdict.</div></div><div><h3>{html.escape(c['id'])}</h3>"
            f"<div class=words><b>Sung:</b> {html.escape(c['words'])}</div><div class=meta>{html.escape(c['action'])}</div>"
            + (f"<div class=meta>In the current cut: {c['used']:.1f} s.</div>" if c['used'] is not None else "")
            + (f"<div class=meta>Earlier review (a hint): {html.escape(str(c['verdict']))}, "
               f"{html.escape(c['reason'])}</div>" if c['verdict'] else "") +
            f"<div class=row><button class=k>Keep</button><button class=d>Drop</button> <span class=meta>Suggested: {default}</span><span class=meta>Sync:</span>"
            f"<button class=sy data-v=right>right</button><button class=sy data-v=early>mouth early</button>"
            f"<button class=sy data-v=late>mouth late</button></div>"
            f"<textarea placeholder='Notes: which words or frames to keep, what is wrong'></textarea></div></div>"
            f"<div class=strip><div class=sw style='width:{-(-c['n'] // EVERY) * TW}px;background-image:url(\""
            f"{html.escape(c['strip'])}\")'><div class=rng hidden></div><div class=cur></div></div></div>"
            f"<div class=meta>Every 3rd frame, numbered in take frames; click a frame to go there. Yellow: where the "
            f"video is. Green to red: IN to OUT (OUT is the first frame not used).</div></div>")
    H.append("<p class=meta>Picks are kept in this browser. &ldquo;Copy picks&rdquo; puts them on the clipboard as "
             "JSON; send that to the lead (or the producer, where the studio has one). What you keep is placed in the lip-sync timeline and locked.</p>")
    H.append("""<script>
const K=__KEY__;let S={};
try{S=JSON.parse(localStorage.getItem(K)||'{}')||{}}catch(e){}
const shown=new Set([...document.querySelectorAll('.card')].map(c=>c.id));
Object.keys(S).forEach(id=>{if(!shown.has(id))delete S[id]});
const FPSF=__FPS__,TW=192,EV=3,mtc=f=>{const t=f/FPSF,m=Math.floor(t/60),s=(t-60*m);return m+':'+(s<10?'0':'')+s.toFixed(2)};
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}sum()};
function sum(){const v=Object.values(S);document.getElementById('sum').textContent=
 v.filter(x=>x.pick=='keep').length+' kept · '+v.filter(x=>x.pick=='drop').length+' dropped · '+
 (document.querySelectorAll('.card').length-v.filter(x=>x.pick).length)+' to judge'}
const FR={};
document.querySelectorAll('.card').forEach(c=>{const v=c.querySelector('video'),s=()=>S[c.id]||(S[c.id]={});
 if(!S[c.id])S[c.id]={pick:c.dataset.default};
 const fps=+c.dataset.fps,n=+c.dataset.n,off=+c.dataset.off,film=f=>Math.round(off*FPSF)+Math.ceil(f*FPSF/fps-1e-9);
 const tf=c.querySelector('.tf'),ff0=c.querySelector('.ff0'),tc=c.querySelector('.tc'),cur=c.querySelector('.cur'),
  rng=c.querySelector('.rng'),stp=c.querySelector('.strip'),iI=c.querySelector('input.in'),iO=c.querySelector('input.out'),
  fI=c.querySelectorAll('.io .ff')[0],fO=c.querySelectorAll('.io .ff')[1],uI=c.querySelector('.meter u.i'),uO=c.querySelector('.meter u.o'),
  lp=c.querySelector('.lp');
 let f=0,loop=false;
 const clamp=x=>Math.max(0,Math.min(n-1,x));
 const show=(x,scroll)=>{f=x;FR[c.id]=x;tf.textContent=x;const g=film(x);ff0.textContent=g;tc.textContent='master '+mtc(g);
  cur.style.left=(Math.floor(x/EV)*TW)+'px';
  if(scroll){const L=Math.floor(x/EV)*TW;if(L<stp.scrollLeft||L+TW>stp.scrollLeft+stp.clientWidth)stp.scrollLeft=L-stp.clientWidth/2+TW/2}};
 const frameOf=t=>clamp(Math.floor(t*fps+1e-3));
 const seek=x=>{x=clamp(x);v.currentTime=(x+0.5)/fps;show(x,true)};
 const step=d=>{v.pause();loop=false;lp.classList.remove('on');lp.textContent='Play IN to OUT';seek(f+d)};
 const io=()=>{const a=S[c.id]?.in,b=S[c.id]?.out;iI.value=a??'';iO.value=b??'';
  fI.textContent=a!=null?'film '+film(a):'';fO.textContent=b!=null?'film '+film(b):'';
  uI.hidden=a==null;uO.hidden=b==null;if(a!=null)uI.style.left=(100*a/n)+'%';if(b!=null)uO.style.left=(100*b/n)+'%';
  const A=a??0,B=b??n;rng.hidden=a==null&&b==null;rng.style.left=(Math.floor(A/EV)*TW)+'px';
  rng.style.width=Math.max(4,Math.ceil(B/EV)*TW-Math.floor(A/EV)*TW)+'px'};
 const setv=(k,x)=>{x=(x===''||x==null||isNaN(+x))?null:Math.max(0,Math.min(n,Math.round(+x)));s()[k]=x;
  s()[k+'Film']=x==null?null:film(x);save();io()};
 c.querySelectorAll('.st button').forEach(b=>b.onclick=()=>{step(+b.dataset.d);v.focus()});
 c.querySelector('.si').onclick=()=>{v.pause();setv('in',f)};
 c.querySelector('.so').onclick=()=>{v.pause();setv('out',f)};
 iI.onchange=()=>setv('in',iI.value);iO.onchange=()=>setv('out',iO.value);
 v.addEventListener('keydown',e=>{if(e.code=='Comma'||e.code=='Period'){e.preventDefault();step((e.code=='Comma'?-1:1)*(e.shiftKey?5:1))}});
 c.querySelector('.sw').onclick=e=>{const r=e.currentTarget.getBoundingClientRect();v.pause();
  seek(Math.floor((e.clientX-r.left)/TW)*EV);v.focus()};
 const range=()=>{const a=S[c.id]?.in??0,b=S[c.id]?.out??n;return [a,Math.max(a+1,b)]};
 lp.onclick=()=>{if(loop){loop=false;v.pause();lp.classList.remove('on');lp.textContent='Play IN to OUT';return}
  const [a]=range();loop=true;lp.classList.add('on');lp.textContent='Stop loop';v.currentTime=(a+0.02)/fps;v.play()};
 const tick=(t)=>{const x=frameOf(t);if(loop){const [a,b]=range();if(x>=b||x<a){v.currentTime=(a+0.02)/fps;show(a,true);return}}
  if(x!==f)show(x,!v.paused||true)};
 if('requestVideoFrameCallback' in v){const cb=(now,m)=>{tick(m.mediaTime);v.requestVideoFrameCallback(cb)};v.requestVideoFrameCallback(cb)}
 v.addEventListener('timeupdate',()=>tick(v.currentTime));
 v.addEventListener('seeked',()=>{if(!loop)show(frameOf(v.currentTime),true)});
 v.addEventListener('ended',()=>{if(loop){const [a]=range();v.currentTime=(a+0.02)/fps;v.play()}});
 v.addEventListener('pause',()=>{if(loop&&!v.ended){loop=false;lp.classList.remove('on');lp.textContent='Play IN to OUT'}});
 io();show(0,false);
 const paint=()=>{const p=S[c.id]?.pick,y=S[c.id]?.sync;c.classList.toggle('keep',p=='keep');c.classList.toggle('drop',p=='drop');
  c.querySelector('.k').classList.toggle('on',p=='keep');c.querySelector('.d').classList.toggle('on',p=='drop');
  c.querySelectorAll('.sy').forEach(b=>b.classList.toggle('on',b.dataset.v==y));
  c.querySelector('textarea').value=S[c.id]?.note||''};
 paint();
 c.querySelector('.k').onclick=()=>{s().pick=S[c.id].pick=='keep'?null:'keep';save();paint()};
 c.querySelector('.d').onclick=()=>{s().pick=S[c.id].pick=='drop'?null:'drop';save();paint()};
 c.querySelectorAll('.sy').forEach(b=>b.onclick=()=>{s().sync=S[c.id].sync==b.dataset.v?null:b.dataset.v;save();paint()});
 c.querySelector('textarea').oninput=e=>{s().note=e.target.value;save()};
 const pos=c.querySelector('.meter b');
 v.addEventListener('play',()=>document.querySelectorAll('video').forEach(o=>{if(o!==v)o.pause()}));
 v.addEventListener('timeupdate',()=>{pos.style.left=(100*v.currentTime/(v.duration||1))+'%'});
});
sum();
document.getElementById('copy').onclick=()=>{const o={};document.querySelectorAll('.card').forEach(c=>{if(S[c.id])
 o[c.id]={pick:S[c.id].pick||null,sync:S[c.id].sync||null,note:S[c.id].note||'',
  fps:+c.dataset.fps,in:S[c.id].in??null,out:S[c.id].out??null,inFilm:S[c.id].inFilm??null,outFilm:S[c.id].outFilm??null}});
 const txt=JSON.stringify({page:__PAGE__,pageBuilt:__BUILT__,frames:'in/out are take frames at the take fps, out exclusive; inFilm/outFilm are master frames at '+FPSF+' fps',picks:o},null,1);
 const ok=()=>{document.getElementById('cm').textContent='copied'};
 const old=()=>{const t=document.createElement('textarea');t.value=txt;document.body.appendChild(t);t.select();   // no clipboard API (insecure context)
  try{document.execCommand('copy');ok()}catch(e){document.getElementById('cm').textContent='copy failed: select the text by hand'}t.remove()};
 if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(txt).then(ok,old);else old()};
</script>""")
    page = "\n".join(H).replace("__KEY__", json.dumps(args.key)).replace("__FPS__", str(FPS)).replace(
        "__PAGE__", json.dumps(os.path.relpath(out_page, ROOT)))
    built = K.stamp()   # one stamp: shown at the top and exported as pageBuilt
    page = page.replace("__BUILT__", json.dumps(built))
    page = K.page(args.title, page, store=args.key, styles=css, generated_by="build_lipsync_pick.py", built=built)
    out_page.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_page.with_suffix(".html.part")
    tmp.write_text(page, encoding="utf-8")
    tmp.rename(out_page)
    print(f"{out_page}: {len(cards)} takes, {tot:.1f} s")


if __name__ == "__main__":
    main()
