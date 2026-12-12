#!/usr/bin/env python3
"""Builds two example pages with pagekit, from made-up data: a generate-now page and a review page. Use it to see
the format, to check the kit after a change (screenshots at 1440 and 390 px, light and dark), and as the pattern
a project builder copies.

    python3 pagekit_demo.py --out <empty folder>

Writes <out>/generate-now.html, <out>/review.html and small example pictures (SVG); with ffmpeg on the path, also
two short test videos for the paused players. Standard library otherwise.
"""
import argparse
import datetime
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagekit as K  # noqa: E402


def svg(path: Path, w, h, colour, label):
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                    f'<rect width="100%" height="100%" fill="{colour}"/><text x="50%" y="52%" font-family="sans-serif" '
                    f'font-size="{h // 8}" fill="#fff" text-anchor="middle">{label}</text></svg>')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    out = a.out
    (out / "media").mkdir(parents=True, exist_ok=True)
    for name, col in [("wall-north", "#3b5b7a"), ("lead-front", "#7a3b5b"), ("guitar", "#5b7a3b"), ("try-a", "#444"), ("try-b", "#665")]:
        svg(out / "media" / f"{name}.svg", 1920, 1080, col, name)
    vids = []
    if shutil.which("ffmpeg"):
        for k, src in [("take-a", "testsrc2"), ("take-b", "smptebars")]:
            f = out / "media" / f"{k}.mp4"
            if not f.exists():
                subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"{src}=size=640x360:rate=30", "-t", "2",
                                "-pix_fmt", "yuv420p", str(f)], check=True)
            vids.append(f"media/{k}.mp4")
    built = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    ref = lambda n, use, tag=None: {"src": f"media/{n}.svg", "label": f"07-sheets/out/{n}.jpg", "copy": f"07-sheets/out/{n}.jpg", "use": use, "tag": tag}
    cards = [
        {"id": "S010", "title": "the lead on the roof, wide", "refs": [ref("wall-north", "the background wall", "@wall_north"), ref("lead-front", "the singer, face and costume", "@lead")],
         "first": True, "prompt": "@wall_north is the background wall. @lead is the singer at the front of the roof.\nCamera: 24 mm, slow push in from 6 m to 4 m.\n[0-2s] she lifts the microphone. [2-4s] she sings the first line to the lens."},
        {"id": "S020", "title": "the guitar close-up", "refs": [ref("guitar", "the guitar: body, strings and strap", "@guitar")],
         "prompt": "@guitar is the guitar. Close-up on the strings; the hand strums twice. No letters anywhere."},
        {"id": "S030", "title": "the crowd from the stage", "refs": [ref("wall-north", "the background wall", "@wall_north"),
         {"src": "media/crowd.svg", "label": "07-sheets/out/crowd.jpg", "use": "the crowd sheet", "tag": "@crowd"}],
         "prompt": "@crowd fills the floor below the stage."},
    ]
    missing = lambda c: [r["label"] for r in c["refs"] if not (out / r["src"]).exists()]
    run, later = K.split_runnable(cards, missing)
    body = K.header(f"Example film · take batch 01 · generate now · built {built}", "Takes to run now",
                    "<p>Only what you can run now; cards waiting for a picture are folded under <i>Later</i> at the bottom.</p>",
                    ["<b>Route:</b> attach the pictures in order (drag each straight in: it is the full-size file), paste the prompt, generate.",
                     "<b>Order:</b> top to bottom; the card marked <i>run first</i>, then tell me.",
                     "<b>Saving:</b> name each download as shown."])
    body += K.tick_bar("made")
    body += K.section("1 · Takes", "".join(
        K.card(c["id"], c["title"], settings="video · 720p · 16:9 · 6 s · 2 outputs · sound off", refs=c["refs"], prompt=c["prompt"],
               save_as=f"09-takes/out/{c['id']}-t01.mp4", save_copy=f"{c['id']}-t01.mp4",
               tags=[("run first", "first")] if c.get("first") else []) for c in run))
    body += K.later(later, missing, name=lambda f: Path(f).stem)
    dec = K.decisions([
        {"id": "T1", "question": "Run the two takes now?", "context": "About 36 credits first pass.", "options": ["Yes", "Run-first only", "Not yet (note)"], "default": "Run-first only"},
        {"id": "T2", "question": "The crowd sheet: make it next?", "options": ["Yes", "No"], "default": "Yes"},
    ], project="example-film", page="generate-now-t01.html", checkpoint="takes-t01-run", built=built)
    body += K.sources("Sources: <code>09-takes/prompts/cards-t01.json</code>. Built by <code>pagekit_demo.py</code>.")
    (out / "generate-now.html").write_text(K.page("Takes t01 · generate now", body, store="example-film:generate-now-t01",
                                                  generated_by="pagekit_demo.py", decisions=dec))

    clip = lambda i, fallback: vids[i] if vids else fallback
    rbody = K.header(f"Example film · take batch 01 · review · built {built}", "Take batch 01: review",
                     "<p>Every decision sits on its picture or clip: answer it where you are looking. Each one is "
                     "pre-ticked with my call; change only what you disagree with. Nothing plays by itself; click a "
                     "picture to open it full size.</p>")
    rbody += K.review_card("S010", "the lead on the roof, wide", verdict="Pick S010-t01", why="Her face holds through the push in.",
                           pick={"question": "Which take goes in the cut?", "default": "S010-t01.mp4",
                                 "items": [{"value": "S010-t01.mp4", "src": clip(0, "media/try-a.svg"), "caption": "<code>S010-t01.mp4</code>",
                                            "why": "My call: the face holds, the microphone stays in frame."},
                                           {"value": "S010-t02.mp4", "src": clip(1, "media/try-b.svg"), "caption": "<code>S010-t02.mp4</code>",
                                            "why": "Loses the microphone at 4 s."}],
                                 "also": ["Redo both (note)"]},
                           checks=["face against the sheet at 1:1", "the microphone in every frame", "no letters"])
    rbody += K.review_card("S020", "the guitar close-up", verdict="Redo", why="Six strings became seven.",
                           media=[{"src": "media/try-a.svg", "caption": "<code>S020-t01.mp4</code>"}],
                           choice={"question": "This take", "options": ["Redo in batch 02", "Keep it, fix in the edit"],
                                   "default": "Redo in batch 02"})
    rbody += K.review_card("S030", "the crowd from the stage", missing="09-takes/out/S030-t01.mp4")
    rbody += K.section("2 · Sheet", K.choice("SH1", "Is this the lead's costume?", ["Yes", "No (note)"], "Yes",
                                             media=[{"src": "media/lead-front.svg", "caption": "<code>07-sheets/out/lead-front.jpg</code>"}],
                                             context="Front view; the jacket and the boots are what the takes copy."))
    rbody += "<h2>Notes</h2>" + K.md("A **Markdown** note with a table:\n\n| Take | Seconds |\n|---|---|\n| S010 | 6 |\n| S020 | 4 |\n")
    rdec = K.decisions([
        {"id": "B2", "question": "Run batch 02 tomorrow?", "context": "About 24 credits; nothing runs before you answer.",
         "options": ["Yes", "Not yet (note)"], "default": "Not yet (note)"},
    ], project="example-film", page="review-t01.html", checkpoint="takes-t01-review", built=built)
    (out / "review.html").write_text(K.page("Takes t01 · review", rbody, store="example-film:review-t01",
                                            generated_by="pagekit_demo.py", decisions=rdec))
    print(f"wrote {out / 'generate-now.html'} ({len(run)} runnable, {len(later)} later) and {out / 'review.html'}"
          + ("" if vids else " (no ffmpeg: pictures instead of videos)"))


if __name__ == "__main__":
    main()
