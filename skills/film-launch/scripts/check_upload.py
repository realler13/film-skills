#!/usr/bin/env python3
"""check_upload: check the file that will be uploaded before anyone writes a claim about it.

  python3 check_upload.py FILM.mp4 [--size 3840x2160] [--fps 24] [--frames N] [--seconds S]
                                   [--sha256 HEX] [--max-bytes N] [--max-seconds S] [--json OUT.json]

FILM is the upload file film-finish handed over (named in 13-final/FINAL.md, kept in 13-final/master/out/), not
the ProRes master. In the project layout the record goes to --json 13-final/launch/upload-check.json.

Checks (each only when its option is given, except the colour tags, which are always checked):
  size        the video stream is exactly --size (for example 3840x2160 for a 4K upload).
  fps         the stream's frame rate is --fps (24, 25, 30, or a ratio such as 30000/1001).
  frames      the stream holds exactly --frames frames (counted from packets; the approved cut's count).
  seconds     the container's duration is within half a frame of --seconds.
  colour      color_primaries, color_transfer and color_space are all bt709 (an untagged or mixed file is a
              FAIL: one television played two oddly tagged films wrong in November 2026).
  sha256      the file's SHA-256 equals --sha256 (the hash FINAL.md records), so the pack describes the file
              that was approved.
  bytes       the file is at most --max-bytes (a platform's size limit on the day; X's is not recorded).
  length      the duration is at most --max-seconds (a platform's length limit on the day).

Prints one line per check, then a summary. --json writes the probe and the results beside its final name, then
renames it into place. Exit 0 when every check passes, 1 on a failure, 2 on a usage error or when ffprobe is missing.
Reads the film only; never re-encodes. Needs ffprobe on PATH. Standard library.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys
from fractions import Fraction
from pathlib import Path


def probe(path):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
           "-show_entries", "stream=codec_name,width,height,r_frame_rate,pix_fmt,color_primaries,color_transfer,"
           "color_space,nb_read_packets:format=duration,size", "-of", "json", str(path)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"check_upload: ffprobe failed on {path}: {out.stderr.strip()[:300]}")
    data = json.loads(out.stdout)
    if not data.get("streams"):
        sys.exit(f"check_upload: {path} has no video stream")
    return data["streams"][0], data.get("format", {})


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", help="the 4K upload file, 13-final/master/out/<slug>-4k-upload-vNN.mp4")
    ap.add_argument("--size", help="WxH, for example 3840x2160")
    ap.add_argument("--fps", help="24, 30, 30000/1001 ...")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--seconds", type=float)
    ap.add_argument("--sha256", help="the hash 13-final/FINAL.md records")
    ap.add_argument("--max-bytes", type=int)
    ap.add_argument("--max-seconds", type=float)
    ap.add_argument("--json", help="where to write the record, normally 13-final/launch/upload-check.json")
    a = ap.parse_args()
    if not shutil.which("ffprobe"):
        print("check_upload: ffprobe is not on PATH", file=sys.stderr)
        return 2
    film = Path(a.film)
    if not film.is_file():
        print(f"check_upload: {film} does not exist", file=sys.stderr)
        return 2

    s, fmt = probe(film)
    rate = Fraction(s.get("r_frame_rate", "0/1"))
    dur = float(fmt.get("duration") or 0)
    nbytes = film.stat().st_size
    frames = int(s.get("nb_read_packets") or 0)
    results = []

    def check(name, ok, detail):
        results.append({"check": name, "ok": bool(ok), "detail": detail})

    if a.size:
        w, h = (int(v) for v in a.size.lower().split("x"))
        check("size", (s.get("width"), s.get("height")) == (w, h), f"{s.get('width')}x{s.get('height')} (wanted {w}x{h})")
    if a.fps:
        check("fps", rate == Fraction(a.fps), f"{s.get('r_frame_rate')} (wanted {a.fps})")
    if a.frames is not None:
        check("frames", frames == a.frames, f"{frames} (wanted {a.frames})")
    if a.seconds is not None and rate:
        check("seconds", abs(dur - a.seconds) <= 0.5 / float(rate), f"{dur:.3f} s (wanted {a.seconds:.3f})")
    tags = (s.get("color_primaries"), s.get("color_transfer"), s.get("color_space"))
    check("colour", tags == ("bt709",) * 3, f"primaries {tags[0]}, transfer {tags[1]}, matrix {tags[2]} (wanted bt709 for all three)")
    if a.sha256:
        got = sha256(film)
        ok = got == a.sha256.strip().lower()
        check("sha256", ok, f"{got[:16]}... (wanted {a.sha256[:16]}...)" if ok else f"{got} (wanted {a.sha256.strip().lower()})")
    if a.max_bytes is not None:
        check("bytes", nbytes <= a.max_bytes, f"{nbytes:,} bytes (limit {a.max_bytes:,})")
    if a.max_seconds is not None:
        check("length", dur <= a.max_seconds, f"{dur:.2f} s (limit {a.max_seconds:g})")

    for r in results:
        print(("PASS " if r["ok"] else "FAIL ") + f"{r['check']:8} {r['detail']}")
    fails = sum(not r["ok"] for r in results)
    print(f"{film.name}: {s.get('codec_name')} {s.get('width')}x{s.get('height')} {s.get('r_frame_rate')} fps, "
          f"{frames} frames, {dur:.3f} s, {nbytes / 1e6:.1f} MB, {s.get('pix_fmt')}; {fails} failure(s)")
    if a.json:
        dest = Path(a.json)
        tmp = dest.with_name(dest.name + ".part")
        tmp.write_text(json.dumps({"file": film.name, "stream": s, "format": fmt, "checks": results}, indent=2) + "\n")
        os.replace(tmp, dest)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
