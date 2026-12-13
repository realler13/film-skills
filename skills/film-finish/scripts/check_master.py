#!/usr/bin/env python3
"""check_master: check a finished master or upload file against what was approved, before it is handed on.

  python3 check_master.py FILM [--kind upload|master] [--size 3840x2160] [--fps 24] [--frames N | --ref APPROVED]
                          [--loudness] [--black-frame F ...] [--black-scan] [--captions FILM.en.vtt]
                          [--json OUT.json]

Run it on the mezzanine master and on the upload file the moment they are made (film-finish), and record the
result in FINAL.md. In the project layout (film-project's references/layout.md) the master, the upload file and the
captions are in 13-final/master/out/ (<slug>-4k-master-vNN.mov, <slug>-4k-upload-vNN.mp4, <slug>.en.vtt), the
approved cut for --ref is 11-cut/out/<slug>-cut-vNN.mp4, the --json report goes in 13-final/master/ (tracked), and
the record is 13-final/FINAL.md. film-launch's check_upload.py checks the same upload file again, later, before any text makes
a claim about it; the two do not replace each other.

Checks:
  size       the video stream is exactly --size (3840x2160, 1920x1080; also 4k or 1080p).
  fps        the stream's frame rate is --fps (24, 25, 30 or a ratio such as 30000/1001).
  frames     the video stream holds exactly --frames frames, counted from packets. With --ref APPROVED the
             expected count, fps and duration are read from the approved cut instead (the 720p cut the director
             approved at C10): a master is the approved cut at a new size, never a different length.
  duration   video and audio stream durations agree within one frame, and with --ref, the container duration is
             within one frame of the approved cut's.
  audio      there is exactly one audio stream (48 kHz expected; another rate is reported, not failed).
  colour     for --kind upload (the default): color_primaries, color_transfer and color_space are all bt709 and
             the range is tv (limited). For --kind master the tags are reported only (a ProRes from an upscaler
             may carry none; the upload encode writes them).
  faststart  for an .mp4 upload: the moov atom comes before mdat, so a player can start before the whole file
             has arrived.
  loudness   with --loudness: integrated loudness and true peak (ffmpeg ebur128). With --ref as well, the
             integrated loudness must be within 0.5 LU of the approved cut's: the master keeps the approved mix,
             it is not normalised again without the director's yes.
  black      with --black-frame F (repeatable): film frame F, which is black in the approved cut, has a mean luma
             of at most 16.5 in 8-bit codes (64 + 2 in 10-bit). A level filter that lifts black (film 2's first
             1080p export had black at 18) fails here.
  black scan with --black-scan: every black stretch of a quarter second or more (ffmpeg blackdetect on a
             480 px wide copy). With --ref, each stretch must match one in the approved cut within two frames at
             both ends, and the approved cut's stretches must all be there: a black hole the cut does not have
             (a dropped segment, a missing layer over a black base) fails, and so does a fade that went missing.
             Without --ref the stretches are listed for a person to judge.
  captions   with --captions FILE.vtt: FILE.vtt and the .srt of the same name both exist, hold the same number of
             cues, and no cue ends after the film. The caption files travel beside the upload file.

Prints one line per check, then PASS or FAIL. --json writes the probe and the results beside its final name, then
renames it into place. Exit 0 when every check passes, 1 on a failure, 2 on a usage error or a missing tool.
Reads files only; never re-encodes. Needs ffprobe (and ffmpeg for --loudness, --black-frame and --black-scan).
Standard library. Tested on synthetic files with ffmpeg n9.1, November 2026.
"""
import argparse, json, os, re, shutil, struct, subprocess, sys
from fractions import Fraction


def run(cmd):
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        print(f"check_master: {' '.join(cmd[:3])} ... failed: {out.stderr.strip()[:300]}", file=sys.stderr)
        sys.exit(2)
    return out


def probe(path):
    out = run(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
               "stream=index,codec_type,codec_name,profile,width,height,r_frame_rate,pix_fmt,color_primaries,"
               "color_transfer,color_space,color_range,nb_read_packets,duration,sample_rate,channels"
               ":format=duration,size,format_name", "-of", "json", path])
    data = json.loads(out.stdout)
    v = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
    a = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not v:
        print(f"check_master: {path} has no video stream", file=sys.stderr)
        sys.exit(2)
    return v[0], a, data.get("format", {})


def atoms(path):
    """Top-level MP4 atoms in order, as (type, offset). Reads headers only."""
    found = []
    with open(path, "rb") as fh:
        size = os.fstat(fh.fileno()).st_size
        pos = 0
        while pos + 8 <= size and len(found) < 64:
            fh.seek(pos)
            n, kind = struct.unpack(">I4s", fh.read(8))
            if n == 1:
                n = struct.unpack(">Q", fh.read(8))[0]
            elif n == 0:
                n = size - pos
            found.append((kind.decode("latin-1"), pos))
            if n < 8:
                break
            pos += n
    return found


def loudness(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-map", "0:a:0", "-af",
                          "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    tail = out.stderr[out.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
    if not i:
        return None, None
    return float(i.group(1)), (float(p.group(1)) if p and p.group(1) != "-inf" else None)


def frame_mean(path, n, bits):
    fmt = "gray" if bits == 8 else "gray10le" if bits == 10 else "gray12le" if bits == 12 else "gray16le"
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"select=eq(n\\,{n}),extractplanes=y",
                          "-frames:v", "1", "-pix_fmt", fmt, "-f", "rawvideo", "-"], capture_output=True)
    buf = out.stdout
    if not buf:
        return None
    if bits == 8:
        vals = buf
    else:
        vals = struct.unpack(f"<{len(buf) // 2}H", buf)
    mean = sum(vals) / len(vals)
    return mean / (1 << (bits - 8)) if bits > 8 else mean


def black_stretches(path):
    """Black stretches as (start s, end s), from blackdetect on a small copy (faster at 4K, same answer for black)."""
    out = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-map", "0:v:0", "-vf",
                          "scale=480:-2,blackdetect=d=0.25:pix_th=0.10", "-an", "-f", "null", "-"],
                         capture_output=True, text=True)
    if out.returncode:
        sys.exit("check_master: black scan failed")
    return [(float(a), float(b)) for a, b in
            re.findall(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)", out.stderr)]


def cue_times(path):
    """Cue (start, end) seconds of a VTT or SRT file."""
    ts = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{3})"
    cues = []
    for m in re.finditer(ts + r"\s*-->\s*" + ts, open(path, encoding="utf-8-sig").read()):
        g = m.groups()
        def sec(h, mi, se, ms):
            return int(h or 0) * 3600 + int(mi) * 60 + int(se) + int(ms) / 1000
        cues.append((sec(*g[:4]), sec(*g[4:])))
    return cues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--kind", choices=["upload", "master"], default="upload")
    ap.add_argument("--size")
    ap.add_argument("--fps")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--ref", help="the approved cut: expected frames, fps, duration (and loudness with --loudness)")
    ap.add_argument("--loudness", action="store_true")
    ap.add_argument("--black-frame", type=int, action="append", default=[])
    ap.add_argument("--black-scan", action="store_true")
    ap.add_argument("--captions", help="the caption file (.vtt); the .srt of the same name is checked too")
    ap.add_argument("--json", help="write the report here; in the layout 13-final/master/<name>.check.json")
    a = ap.parse_args()
    if not shutil.which("ffprobe") or ((a.loudness or a.black_frame or a.black_scan) and not shutil.which("ffmpeg")):
        print("check_master: needs ffprobe (and ffmpeg for --loudness, --black-frame and --black-scan) on PATH",
              file=sys.stderr)
        sys.exit(2)
    for p in [a.film] + ([a.ref] if a.ref else []):
        if not os.path.isfile(p):
            print(f"check_master: no file {p}", file=sys.stderr)
            sys.exit(2)
    if a.frames is not None and a.ref:
        print("check_master: give --frames or --ref, not both", file=sys.stderr)
        sys.exit(2)
    size = {"4k": "3840x2160", "uhd": "3840x2160", "1080p": "1920x1080"}.get((a.size or "").lower(), a.size)

    v, auds, fmt = probe(a.film)
    rate = Fraction(v.get("r_frame_rate", "0/1"))
    frames = int(v.get("nb_read_packets") or 0)
    results = []

    def check(name, ok, detail):
        results.append({"check": name, "ok": ok, "detail": detail})
        print(f"{'ok  ' if ok else 'FAIL'} {name:<10} {detail}")

    exp_frames, exp_rate, exp_dur, ref_info = a.frames, None, None, None
    if a.fps:
        exp_rate = Fraction(a.fps)
    if a.ref:
        rv, ra, rf = probe(a.ref)
        exp_frames = int(rv.get("nb_read_packets") or 0)
        exp_rate = exp_rate or Fraction(rv.get("r_frame_rate", "0/1"))
        exp_dur = float(rf.get("duration") or 0)
        ref_info = {"file": a.ref, "frames": exp_frames, "fps": str(exp_rate), "duration": exp_dur}

    got = f"{v.get('width')}x{v.get('height')}"
    if size:
        check("size", got == size, f"{got} (expected {size})")
    else:
        print(f"info size       {got}")
    if exp_rate:
        check("fps", rate == exp_rate, f"{rate} (expected {exp_rate})")
    else:
        print(f"info fps        {rate}")
    if exp_frames is not None:
        check("frames", frames == exp_frames, f"{frames} (expected {exp_frames}{', from ' + a.ref if a.ref else ''})")
    else:
        print(f"info frames     {frames} (give --frames or --ref to check it)")

    one = float(1 / rate) if rate else 0.05
    vdur = float(v.get("duration") or fmt.get("duration") or 0)
    check("audio", len(auds) == 1, f"{len(auds)} audio stream(s)" + (
        f", {auds[0].get('codec_name')} {auds[0].get('sample_rate')} Hz {auds[0].get('channels')} ch" if auds else ""))
    if auds and auds[0].get("sample_rate") != "48000":
        print(f"note audio      sample rate {auds[0].get('sample_rate')}, not 48000")
    if auds:
        adur = float(auds[0].get("duration") or fmt.get("duration") or 0)
        check("duration", abs(adur - vdur) <= one + 1e-6, f"video {vdur:.3f} s, audio {adur:.3f} s (within one frame, {one:.4f} s)")
    if exp_dur:
        fdur = float(fmt.get("duration") or 0)
        check("length", abs(fdur - exp_dur) <= one + 1e-6, f"{fdur:.3f} s (approved cut {exp_dur:.3f} s)")

    tags = {k: v.get(k, "unknown") for k in ("color_primaries", "color_transfer", "color_space", "color_range")}
    tagtext = ", ".join(f"{k.split('_')[1]} {t}" for k, t in tags.items())
    if a.kind == "upload":
        ok = all(tags[k] == "bt709" for k in ("color_primaries", "color_transfer", "color_space")) and tags["color_range"] == "tv"
        check("colour", ok, tagtext)
        if a.film.lower().endswith((".mp4", ".m4v", ".mov")):
            order = [k for k, _ in atoms(a.film)]
            if "moov" in order and "mdat" in order:
                check("faststart", order.index("moov") < order.index("mdat"), "moov before mdat" if order.index("moov") < order.index("mdat") else "moov after mdat (remux with -movflags +faststart)")
            else:
                check("faststart", False, f"top-level atoms {order[:8]}")
    else:
        print(f"info colour     {tagtext} (master: reported only)")

    loud = None
    if a.loudness and auds:
        i, p = loudness(a.film)
        loud = {"integratedLUFS": i, "truePeakDBFS": p}
        if a.ref:
            ri, rp = loudness(a.ref)
            loud["ref"] = {"integratedLUFS": ri, "truePeakDBFS": rp}
            ok = i is not None and ri is not None and abs(i - ri) <= 0.5
            check("loudness", ok, f"{i} LUFS, peak {p} dBFS (approved cut {ri} LUFS, peak {rp} dBFS)")
        else:
            print(f"info loudness   {i} LUFS integrated, true peak {p} dBFS")

    pix = v.get("pix_fmt", "")
    bits = 12 if "12" in pix else 16 if "16" in pix else 10 if "10" in pix else 8
    for f in a.black_frame:
        m = frame_mean(a.film, f, bits)
        check("black", m is not None and m <= 16.5, f"frame {f}: mean luma {m if m is None else round(m, 2)} (8-bit codes; black is 16)")

    blacks = None
    if a.black_scan:
        mine = black_stretches(a.film)
        blacks = {"film": mine}
        span = lambda xs: ", ".join(f"{x:.2f}-{y:.2f}" for x, y in xs) or "none"
        if a.ref:
            theirs = black_stretches(a.ref)
            blacks["ref"] = theirs
            tol = 2 * one + 1e-6
            near = lambda p, q: abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol
            extra = [p for p in mine if not any(near(p, q) for q in theirs)]
            gone = [q for q in theirs if not any(near(p, q) for p in mine)]
            check("blackscan", not extra and not gone,
                  f"{len(mine)} black stretch(es) s: {span(mine)}; approved cut: {span(theirs)}"
                  + (f"; NOT IN THE CUT: {span(extra)}" if extra else "") + (f"; MISSING: {span(gone)}" if gone else ""))
        else:
            print(f"info blackscan  {len(mine)} black stretch(es) of 0.25 s or more, s: {span(mine)} (give --ref to compare)")

    if a.captions:
        vtt = a.captions
        srt = re.sub(r"\.vtt$", "", vtt, flags=re.I) + ".srt"
        have = [p for p in (vtt, srt) if os.path.isfile(p)]
        if len(have) < 2:
            check("captions", False, f"missing: {', '.join(p for p in (vtt, srt) if p not in have)}")
        else:
            cv, cs = cue_times(vtt), cue_times(srt)
            end = max([e for _, e in cv + cs] or [0])
            fdur = float(fmt.get("duration") or vdur)
            check("captions", bool(cv) and len(cv) == len(cs) and end <= fdur + one,
                  f"{len(cv)} cues in the VTT, {len(cs)} in the SRT; last cue ends {end:.3f} s, film {fdur:.3f} s")

    ok = all(r["ok"] for r in results)
    print("PASS" if ok else "FAIL")
    if a.json:
        rep = {"film": a.film, "kind": a.kind, "video": v, "audio": auds, "format": fmt, "ref": ref_info,
               "loudness": loud, "blackStretches": blacks, "results": results, "pass": ok}
        tmp = a.json + ".part"
        with open(tmp, "w") as fh:
            json.dump(rep, fh, indent=1)
        os.replace(tmp, a.json)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
