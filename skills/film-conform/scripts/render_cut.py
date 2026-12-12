#!/usr/bin/env python3
"""Lay conformed plates end to end over the approved sound: the picture cut.

  render_cut.py --shots shots.json --plates PLATES_DIR --sound SOUND.wav --out OUT.mp4
  render_cut.py --shots shots.json --plates PLATES_DIR --sound SOUND.wav --check

In the film folder standard (film-project, references/layout.md): --shots 06-production/shots.json,
--plates 11-cut/out/plates, --sound the master in 01-song/media/ (or a mix in 11-cut/out/sound/),
--out 11-cut/out/<slug>-rough-vNN.mp4 or <slug>-cut-vNN.mp4, --record 11-cut/cut-vNN.json (the layout keeps
cut records tracked, outside out/), --stills 08-frames/out/current.

The shots file (templates/shots.json.tmpl) is a list of rows, or an object with "shots" and optionally "fps",
"width", "height" and "totalFrames". Frames are zero-based film frames; a shot's length is the next shot's
startFrame minus its own, and the last shot ends at totalFrames (or its own endFrame). An endFrame on any other
row is checked against the next start and otherwise ignored.

What it does:
  1. Checks the timeline (starts rise, no gap), every plate (exact frame count, size, frame rate) and that the
     sound is as long as the picture. --check stops here.
  2. Encodes each shot on its own with no B-frames and a keyframe at its first frame, with the fade applied on
     the film's clock (so it runs unbroken across cuts).
  3. Joins the shots without re-encoding, stamping frame N at exactly N/fps, and only then adds the sound
     (and a caption track, switched off until the viewer selects it: ffmpeg's MP4 muxer marks the first
     subtitle track as shown by default whatever it is told, so the script clears that bit itself).
  4. Checks the result: frame count, every timestamp on the clock, sound and caption tracks present.
  5. Writes OUT beside its final name and renames it into place, plus OUT's cut record (--record PATH, by
     default NAME-cut.json beside OUT):
     shots file, sound and plates with SHA-256 hashes, each shot's film range and provenance.

A shot without a plate stops the run. With --stills DIR such a shot falls back to its still with a slow push
drawn in code, and the run says which shots did; the record marks them "still-move".

An existing OUT is refused: an export someone has watched keeps its name. Standard library, ffmpeg, ffprobe.

Adapted from the picture-cut script of the music video "Please Approve" (per-shot encode, fade on the master
clock, still fallback with an oversampled zoom) and the join of "Arch, by the Way" (exact packet clock).
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path


def die(message):
    raise SystemExit(f"render_cut: {message}")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def frac(value):
    return f"{value.numerator}/{value.denominator}"


def ffprobe(*args):
    run = subprocess.run(["ffprobe", "-v", "error", *args], capture_output=True, text=True)
    if run.returncode != 0:
        die(f"ffprobe failed: {run.stderr.strip()}")
    return run.stdout


def video_info(path):
    streams = json.loads(ffprobe("-select_streams", "v:0", "-count_frames", "-show_entries",
                                 "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(path)))["streams"]
    if not streams:
        die(f"{path} has no video stream")
    s = streams[0]
    return {"width": int(s["width"]), "height": int(s["height"]), "fps": Fraction(s["r_frame_rate"]),
            "frames": int(s["nb_read_frames"])}


def ffmpeg(*args, cwd=None):
    run = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *map(str, args)],
                         capture_output=True, text=True, cwd=cwd)
    if run.returncode != 0:
        die(f"ffmpeg failed: {run.stderr.strip()[-800:]}")
    return run


def load_shots(path, total_arg):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = data["shots"] if isinstance(data, dict) else data
    head = data if isinstance(data, dict) else {}
    if not rows:
        die(f"{path} lists no shots")
    total = total_arg or head.get("totalFrames") or rows[-1].get("endFrame")
    if total is None:
        die("the last shot needs an end: 'totalFrames' in the shots file, 'endFrame' on its row, or --total-frames")
    shots, seen = [], set()
    for n, row in enumerate(rows):
        ident = str(row.get("id", f"{n + 1:02d}"))
        if ident in seen:
            die(f"shot id {ident} appears twice")
        seen.add(ident)
        start = row["startFrame"]
        end = rows[n + 1]["startFrame"] if n + 1 < len(rows) else total
        if n == 0 and start != 0:
            die(f"the first shot starts at {start}, not 0")
        if end <= start:
            die(f"shot {ident}: starts at {start} and the next start (or the end) is {end}")
        if "endFrame" in row and row["endFrame"] != end:
            die(f"shot {ident}: endFrame {row['endFrame']} disagrees with the next start {end} "
                f"(only starts are authoritative: fix or delete the endFrame)")
        shots.append({"id": ident, "start": start, "end": end, "row": row})
    return head, shots, total


def loudness(path):
    """(integrated LUFS, sample peak dBFS) with ffmpeg's ebur128."""
    import re
    run = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-i", str(path), "-map", "0:a:0",
                          "-af", "ebur128=peak=sample", "-f", "null", "-"], capture_output=True, text=True)
    tail = run.stderr[run.stderr.rfind("Summary:"):]
    lufs = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    peak = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    if not (lufs and peak):
        die(f"could not measure the loudness of {path}")
    return float(lufs.group(1)), float(peak.group(1))


def render_shot(shot, source, kind, dest, cfg):
    length = shot["end"] - shot["start"]
    fps, (w, h) = cfg["fps"], cfg["size"]
    if kind == "plate":
        filters = [f"trim=end_frame={length}", "setpts=PTS-STARTPTS"]
        inputs = ["-i", source]
    else:
        # Oversampling the crop avoids whole-pixel jumps during a very slow move.
        z0, z1 = shot["zoom"]
        zoom = f"{z0}+({z1}-{z0})*on/{max(length - 1, 1)}"
        filters = [
            f"scale={w * 3}:{h * 3}:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=limited",
            f"crop={w * 3}:{h * 3}", "setsar=1", "format=yuv444p",
            f"zoompan=z='{zoom}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={length}:s={w}x{h}:fps={frac(fps)}"]
        inputs = ["-i", source]
    filters += ["setsar=1", "format=yuv420p"]
    fade = cfg["fade"]
    if fade and shot["end"] > fade[0]:
        # Put the fade on the film's clock so it stays continuous across cuts.
        start_s, length_s = Fraction(fade[0]) / fps, Fraction(fade[1] - fade[0]) / fps
        filters += [f"setpts=PTS+{float(Fraction(shot['start']) / fps):.9f}/TB",
                    f"fade=t=out:st={float(start_s):.9f}:d={float(length_s):.9f}:c={cfg['fade_color']}",
                    "setpts=PTS-STARTPTS"]
    ffmpeg("-filter_threads", "1", "-threads", "2", *inputs, "-an", "-sn", "-vf", ",".join(filters),
           "-frames:v", length, "-c:v", "libx264", "-threads", "3", "-preset", cfg["preset"], "-crf", cfg["crf"],
           "-bf", "0", "-g", int(round(float(fps) * 2)), "-pix_fmt", "yuv420p", "-color_range", "tv",
           "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
           "-r", frac(fps), "-video_track_timescale", fps.numerator * 1000, dest)
    made = video_info(dest)["frames"]
    if made != length:
        die(f"shot {shot['id']}: {source} gave {made} frames, the edit needs {length}")


def caption_tracks_off(path):
    """Clear the 'enabled' bit of every subtitle track header in an MP4, in place. Returns how many it cleared.

    ffmpeg's MP4 muxer sets that bit on the first subtitle track whatever -disposition says, and players read it
    as "show by default" (learned on film 1, where a player then drew captions over the film's own lyrics).
    One byte per track changes. Only ever called on a file this script has just written under a temporary name.
    """
    import struct

    def boxes(buffer, start, end):
        at = start
        while at + 8 <= end:
            size, kind = struct.unpack(">I4s", buffer[at:at + 8])
            body = at + 8
            if size == 1:
                size = struct.unpack(">Q", buffer[at + 8:at + 16])[0]
                body = at + 16
            elif size == 0:
                size = end - at
            if size < 8:
                break
            yield kind, body, at + size
            at += size

    cleared = 0
    with open(path, "r+b") as handle:
        handle.seek(0, 2)
        file_size = handle.tell()
        at = 0
        while at + 8 <= file_size:
            handle.seek(at)
            size, kind = struct.unpack(">I4s", handle.read(8))
            if size == 1:
                size = struct.unpack(">Q", handle.read(8))[0]
            elif size == 0:
                size = file_size - at
            if size < 8:
                break
            if kind == b"moov":
                handle.seek(at)
                moov = handle.read(size)
                for k, body, end in boxes(moov, 8, len(moov)):
                    if k != b"trak":
                        continue
                    header, handler = None, None
                    for k2, b2, e2 in boxes(moov, body, end):
                        if k2 == b"tkhd":
                            header = b2
                        elif k2 == b"mdia":
                            for k3, b3, e3 in boxes(moov, b2, e2):
                                if k3 == b"hdlr":
                                    handler = moov[b3 + 8:b3 + 12]
                    if header is not None and handler in (b"sbtl", b"subt", b"text", b"clcp"):
                        flags = moov[header + 3]
                        if flags & 1:
                            handle.seek(at + header + 3)
                            handle.write(bytes([flags & 0xFE]))
                            cleared += 1
            at += size
    return cleared


def validate(path, total, cfg, want_captions):
    streams = json.loads(ffprobe("-show_streams", "-of", "json", str(path)))["streams"]
    video = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    subs = [s for s in streams if s["codec_type"] == "subtitle"]
    w, h = cfg["size"]
    if len(video) != 1 or (video[0]["width"], video[0]["height"], video[0]["pix_fmt"]) != (w, h, "yuv420p"):
        die("the export has an unexpected picture size or format")
    step = cfg["fps"].denominator * 1000
    if video[0]["time_base"] != f"1/{cfg['fps'].numerator * 1000}":
        die(f"the export's time base is {video[0]['time_base']}")
    stamps = sorted(int(x) for x in ffprobe("-select_streams", "v:0", "-show_entries", "packet=pts",
                                             "-of", "csv=p=0", str(path)).replace(",", " ").split())
    if stamps != list(range(0, total * step, step)):
        die(f"the export has a missing or mistimed frame ({len(stamps)} packets, {total} expected)")
    if len(audio) != 1:
        die("the export has no sound track")
    if want_captions:
        if len(subs) != 1:
            die("the export is missing its caption track")
        if subs[0].get("disposition", {}).get("default"):
            die("the caption track is on by default")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shots", required=True, help="the shots file")
    ap.add_argument("--plates", required=True, help="folder of conformed plates")
    ap.add_argument("--plate-name", default="shot-{id}.mp4", help="plate file name pattern (default: %(default)s)")
    ap.add_argument("--sound", required=True, help="the approved soundtrack, as long as the film")
    ap.add_argument("--out", help="the film to write; must not exist (not needed with --check)")
    ap.add_argument("--record", help="where to write the cut record; must not exist (default: OUT's name + -cut.json "
                    "beside OUT; in the film folder standard 11-cut/cut-vNN.json, which git tracks)")
    ap.add_argument("--check", action="store_true", help="validate the timeline, plates and sound; write nothing")
    ap.add_argument("--fps", help="frame rate, if the shots file has no 'fps' (24, 30, 30000/1001)")
    ap.add_argument("--size", help="WxH, if the shots file has no 'width' and 'height'")
    ap.add_argument("--total-frames", type=int, help="film length in frames, if the shots file does not give it")
    ap.add_argument("--stills", help="folder of stills: a shot with no plate falls back to its still with a slow push")
    ap.add_argument("--still-name", default="{id}.png", help="still name pattern, unless the row has 'still' (default: %(default)s)")
    ap.add_argument("--still-zoom", default="1:1.025", help="push from:to, unless the row has zoomStart and zoomEnd (default: %(default)s)")
    ap.add_argument("--fade-out", help="A:B, film frames: fade the picture out from frame A to frame B (exclusive)")
    ap.add_argument("--fade-color", default="black", help="colour the picture fades to (default: %(default)s)")
    ap.add_argument("--captions", help="a .vtt or .srt file to add as a caption track, off until selected")
    ap.add_argument("--captions-lang", default="eng", help="language tag of the caption track (default: %(default)s)")
    ap.add_argument("--target-lufs", type=float, help="raise or lower the sound by one plain gain toward this loudness "
                    "(e.g. -14), never letting the peak pass --peak-limit. Default: the sound is left as it is")
    ap.add_argument("--peak-limit", type=float, default=-1.0, help="sample peak ceiling in dBFS for --target-lufs (default: %(default)s)")
    ap.add_argument("--audio-bitrate", default="320k", help="AAC bitrate (default: %(default)s)")
    ap.add_argument("--crf", default="15", help="x264 quality of the cut (default: %(default)s)")
    ap.add_argument("--preset", default="fast", help="x264 preset (default: %(default)s)")
    ap.add_argument("--title", help="title tag written into the film")
    ap.add_argument("--allow-sound-mismatch", action="store_true", help="accept a sound more than one frame longer or shorter than the picture")
    ap.add_argument("--jobs", type=int, default=3, help="shots encoded at once (default: %(default)s)")
    args = ap.parse_args()

    head, shots, total = load_shots(args.shots, args.total_frames)
    fps_text = args.fps or head.get("fps")
    if fps_text is None:
        die("give the frame rate: 'fps' in the shots file or --fps")
    fps = Fraction(str(fps_text))
    if args.size:
        size = tuple(int(n) for n in args.size.lower().split("x"))
    elif "width" in head and "height" in head:
        size = (head["width"], head["height"])
    else:
        die("give the size: 'width' and 'height' in the shots file or --size")
    fade = None
    if args.fade_out:
        a, b = (int(n) for n in args.fade_out.split(":"))
        if not 0 <= a < b <= total:
            die(f"--fade-out {args.fade_out} is outside the film [0, {total})")
        fade = (a, b)
    cfg = {"fps": fps, "size": size, "fade": fade, "fade_color": args.fade_color, "crf": args.crf, "preset": args.preset}

    plates_dir = Path(args.plates)
    sources, problems, fallbacks = [], [], []
    for shot in shots:
        length = shot["end"] - shot["start"]
        plate = plates_dir / args.plate_name.format(id=shot["id"])
        if plate.is_file():
            info = video_info(plate)
            if info["frames"] != length:
                problems.append(f"shot {shot['id']}: plate has {info['frames']} frames, the edit needs {length}")
            if (info["width"], info["height"]) != size:
                problems.append(f"shot {shot['id']}: plate is {info['width']}x{info['height']}, the film is {size[0]}x{size[1]}")
            if info["fps"] != fps:
                problems.append(f"shot {shot['id']}: plate is {frac(info['fps'])} fps, the film is {frac(fps)}")
            sources.append((plate, "plate"))
            continue
        still = None
        if args.stills:
            row = shot["row"]
            still = Path(args.stills) / (row["still"] if row.get("still") else args.still_name.format(id=shot["id"]))
        if still and still.is_file():
            z0, z1 = (float(n) for n in args.still_zoom.split(":"))
            shot["zoom"] = (shot["row"].get("zoomStart", z0), shot["row"].get("zoomEnd", z1))
            if min(shot["zoom"]) < 1:
                problems.append(f"shot {shot['id']}: a zoom below 1 would show outside the still")
            sources.append((still, "still-move"))
            fallbacks.append(shot["id"])
        else:
            problems.append(f"shot {shot['id']}: no plate at {plate}" + (f" and no still at {still}" if still else ""))
            sources.append((None, None))

    sound = Path(args.sound)
    if not sound.is_file():
        die(f"sound not found: {sound}")
    seconds = float(ffprobe("-select_streams", "a:0", "-show_entries", "stream=duration", "-of", "csv=p=0",
                            str(sound)).strip().strip(",") or 0)
    if not seconds:
        seconds = float(ffprobe("-show_entries", "format=duration", "-of", "csv=p=0", str(sound)).strip())
    drift = seconds * float(fps) - total
    if abs(drift) > 1 and not args.allow_sound_mismatch:
        problems.append(f"the sound is {seconds:.3f} s ({seconds * float(fps):.1f} frames), the picture is {total} frames")
    if args.captions and not Path(args.captions).is_file():
        problems.append(f"captions not found: {args.captions}")
    if problems:
        die("the edit does not check:\n  " + "\n  ".join(problems))
    summary = (f"{len(shots)} shots cover {total} frames at {frac(fps)} fps ({float(total / fps):.3f} s), "
               f"{size[0]}x{size[1]}; sound {seconds:.3f} s")
    if fallbacks:
        summary += f"; still fallback for shots {', '.join(fallbacks)}"
    if args.check:
        print("checked: " + summary)
        return
    if not args.out:
        die("give --out (a new name) or --check")
    out = Path(args.out)
    if out.exists():
        die(f"{out} exists. Never export over a name someone has watched: choose a new name")
    record_path = Path(args.record) if args.record else out.with_name(out.stem + "-cut.json")
    if record_path.resolve() == out.resolve():
        die("--record must differ from --out")
    if record_path.exists():
        die(f"{record_path} exists: choose a new name")

    gain = None
    measured = None
    if args.target_lufs is not None:
        lufs, peak = loudness(sound)
        gain = min(args.target_lufs - lufs, args.peak_limit - peak)
        measured = {"lufs": lufs, "peakDbfs": peak, "gainDb": round(gain, 2), "resultLufs": round(lufs + gain, 2)}
        print(f"sound: {lufs:.1f} LUFS, peak {peak:.1f} dBFS, plain gain {gain:+.1f} dB -> {lufs + gain:.1f} LUFS")
        if lufs + gain < args.target_lufs - 0.5:
            print(f"  the peak stops the gain short of {args.target_lufs} LUFS; a limiter would change the mix, "
                  f"so that is the director's decision")

    out.parent.mkdir(parents=True, exist_ok=True)
    step = fps.denominator * 1000
    scale = fps.numerator * 1000
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".cut-") as tmp:
        work = Path(tmp)
        names = [f"cut-{i:04d}.mp4" for i in range(len(shots))]
        with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            jobs = [pool.submit(render_shot, shot, src, kind, work / name, cfg)
                    for shot, (src, kind), name in zip(shots, sources, names)]
            for shot, job in zip(shots, jobs):
                job.result()
                print(f"ready {shot['id']}  [{shot['start']}, {shot['end']})", flush=True)
        (work / "cuts.ffconcat").write_text("ffconcat version 1.0\n" + "".join(f"file '{n}'\n" for n in names))
        # The concat demuxer rounds each boundary to microseconds: stamp frame N at exactly N/fps.
        ffmpeg("-f", "concat", "-safe", "1", "-i", "cuts.ffconcat", "-map", "0:v:0", "-c:v", "copy",
               "-bsf:v", f"setts=pts=N*{step}:dts=N*{step}:duration={step}:time_base=1/{scale}",
               "-video_track_timescale", scale, "picture.mp4", cwd=work)
        # The sound goes on in its own pass, after the picture is whole.
        inputs = ["-i", "picture.mp4", "-i", sound.resolve()]
        maps = ["-map", "0:v:0", "-map", "1:a:0"]
        codecs = ["-c:v", "copy", "-c:a", "aac", "-b:a", args.audio_bitrate]
        if gain is not None:
            codecs += ["-af", f"volume={gain:.2f}dB"]
        if args.captions:
            inputs += ["-i", Path(args.captions).resolve()]
            maps += ["-map", "2:s:0"]
            codecs += ["-c:s", "mov_text", "-metadata:s:s:0", f"language={args.captions_lang}", "-disposition:s:0", "0"]
        if args.title:
            codecs += ["-metadata", f"title={args.title}"]
        ffmpeg(*inputs, *maps, *codecs, "-t", f"{float(total / fps):.6f}", "-movflags", "+faststart", "film.mp4", cwd=work)
        if args.captions:
            caption_tracks_off(work / "film.mp4")
        validate(work / "film.mp4", total, cfg, bool(args.captions))
        version = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0]
        record = {
            "cut": out.name,
            "made": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "clock": f"zero-based film frames at {frac(fps)} fps, out points exclusive",
            "frames": total, "fps": frac(fps), "width": size[0], "height": size[1],
            "shotsFile": {"path": str(args.shots), "sha256": sha256(args.shots)},
            "sound": {"path": str(args.sound), "sha256": sha256(sound), "loudness": measured},
            "captions": ({"path": str(args.captions), "sha256": sha256(args.captions), "default": False}
                         if args.captions else None),
            "fadeOut": list(fade) if fade else None,
            "encode": {"video": f"libx264 crf {args.crf} preset {args.preset}, no B-frames, bt709 limited",
                       "audio": f"aac {args.audio_bitrate}", "ffmpeg": version},
            "shots": [{"id": s["id"], "filmIn": s["start"], "filmOut": s["end"], "kind": kind,
                       "source": str(src), "sha256": sha256(src),
                       **({"provenance": s["row"]["provenance"]} if "provenance" in s["row"] else {}),
                       **({"label": s["row"]["label"]} if "label" in s["row"] else {})}
                      for s, (src, kind) in zip(shots, sources)],
        }
        record_path.parent.mkdir(parents=True, exist_ok=True)
        record_tmp = record_path.with_name("." + record_path.name + ".part")
        record_tmp.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if out.exists() or record_path.exists():
            record_tmp.unlink()
            die(f"{out} or {record_path} appeared while rendering: nothing was replaced")
        os.replace(work / "film.mp4", out)
        os.replace(record_tmp, record_path)
    print("wrote " + str(out))
    print("wrote " + str(record_path))
    print(summary)
    missing = [s["id"] for s in shots if "provenance" not in s["row"]]
    if missing:
        print(f"note: {len(missing)} shot(s) carry no 'provenance' in the shots file (first: {missing[0]})")


if __name__ == "__main__":
    try:
        main()
    except KeyError as missing:
        sys.exit(f"render_cut: a required field is missing: {missing}")
