---
name: film-finish
description: "Finishes an approved film, music video or documentary: the final lock and FINAL.md after the director calls the cut final, the path for each element (Topaz upscale for generated picture, native render at the master size for code-made picture, both for a mixed film), the Topaz run with a free estimate, a credit cap and a resumable job, the frame-for-frame check and the luma offset measured per film, the 4K mezzanine master and the upload file with BT.709 tags, loudness, black and caption checks, then the recipe and the production journal as HTML and PDF. Use when asked to 'upscale the film', 'run Topaz', 'make the 4K master', 'make the upload file', 'final export', 'lock the final cut', 'write the recipe', 'write the production journal', or 'check the master'."
---

# film-finish: from the approved cut to the 4K master, the recipe and the journal

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `13-final/`
(`FINAL.md`, `PRODUCTION-JOURNAL.md`, the job records, checks and `SHA256SUMS` in `13-final/master/`, the upscale,
master, upload file and caption files in `13-final/master/out/`, the recipe and journal pages, PDFs and `img/` in
`13-final/recipe/`) and new folders in `checkpoints/`; it reads the approved cut and base film in `11-cut/out/`;
never create new top-level folders; run film-project's `scripts/check_layout.py <film>` before reporting done.
A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

This is step 11 of the director's process, up to the publication package. It starts when the director calls the
cut final at C10 and ends when the 4K master, the upload file, `FINAL.md`, the recipe and the production journal
exist and pass their checks. The launch texts, thumbnails and posts are `film-launch`; the release page is
`film-publish`; Shorts are `film-shorts`.

Not here: the edit and the conform (`film-conform`), the graphics overlay itself (`film-graphics`), code-made
pictures and their native 4K render (`film-code`), caption timing and credits wording (`film-text`).

Prices, models and platform limits are dated November 2026; re-check before spending. The scripts need a shell
with ffmpeg; on claude.ai without one, the method and the templates still apply.

## The one idea

**The master is the approved cut at a new size, never a different film.** Same frames, same sound, same edit
data. Every step below either makes the picture bigger without changing it, or proves that it did not change.

## 1. Final lock

Only after the director says "final" at C10 (`film-director`). Not before: nothing is upscaled while the cut can
still change, because a second upscale is a second bill.

1. **Name the final.** The approved preview under its final name: same edit, same base, same props. Compare the
   two key by key and list any difference (there should be none, or each one the director asked for).
2. **Write `13-final/FINAL.md`** from `film-director/templates/FINAL.md.tmpl`. This skill fills it in:
   - the final cut's file, size, fps, frame count, duration and SHA-256;
   - the hashes of the **edit data**, the **base film** and the **render props** (the cut's json);
   - what changed after the approved preview, with the director's words;
   - **what the director accepted as it is**: each fault knowingly kept, the fix not made, the dated words;
   - later: the upscale record, the master and upload hashes, the recipe and journal paths.
3. **Checkpoint the source** into a new folder in `checkpoints/` (`film-director/scripts/checkpoint.sh` copies with hard links
   kept) so the final can be rebuilt.
4. **Ask the C10 money question** in the same message as the lock: "Upscale for about N credits, cap N?" with the
   free estimate (section 3). Code-made pieces cost nothing to render again; say so.

`FINAL.md` stops a later session from "fixing" a decision. Read it before touching anything after the lock.

## 2. Which path for each element

| Element | Path | Owner |
|---|---|---|
| Generated picture (takes, moved stills, archive) | Topaz upscale of the base film, then the check | this skill |
| Code-made picture (Three.js, Blender, Remotion as picture, HyperFrames) | rendered again at the master size | `film-code` |
| Graphics overlay | rendered again at the master size over the upscaled base | `film-graphics` |

- **Generated only, graphics on top** (films 1 and 3): upscale the clean base, then render the overlay natively
  over it with the film's own base filter. Type stays sharp, plate-pixel data stays valid.
- **Picture and graphics together** (film 4): one job on the composited film. Simpler, but the model enlarges and
  may re-draw the type, and baked graphics cannot change after the upscale without a new job. Choose it only when
  the director accepts softer type, and record that in `FINAL.md`.
- **All code** (film 5): no upscale; the approved cut rendered again at 3840x2160 and verified frame by frame.
- **Mixed, with full-frame code segments** (film 6 shape; **untested, Nov 2026**, film 6 has no upscale yet):
  upscale only a reel of the generated segments (with 6-frame handles and a frame map, as film 2's patch), render
  the code segments and the overlay natively at 3840x2160, then conform at 4K from the same edit data. Topaz then
  bills nothing for code. The frame count must equal the approved cut's.

Detail, the trade-off table and the mixed plan step by step: `references/paths.md`.

## 3. Topaz

`scripts/upscale.sh` drives the Topaz Labs video API. Proteus (`prob-4`), ProRes 422 HQ, **no frame
interpolation**; the result has no audio.

```bash
B=11-cut/out/<slug>-base-vNN.mp4
scripts/upscale.sh dry $B --size 4k                       # offline: probe and print the request
scripts/upscale.sh status                                 # free
scripts/upscale.sh balance                                # free
scripts/upscale.sh estimate $B --size 4k                  # free: nothing is reserved
MAX_CREDITS=150 scripts/upscale.sh run $B 13-final/master/out/<slug>-base-vNN-4k.mov --size 4k    # SPENDS CREDITS
```

- **`--size` is required**: `4k` (3840x2160), `1080p` (1920x1080) or `WxH`; it must keep the aspect and must not
  shrink the picture. There is no default, so nothing is priced at a size nobody chose.
- **Status, balance and estimate are free.** Show the estimate's lower figure (the one billed) at C10.
- **`run` only with `MAX_CREDITS`, after the director's yes at C10**; the cap is the number in the yes. It refuses
  without it, when the estimate is over it, and when the output exists.
- **The job id is kept** in the job record (`13-final/master/<name>.topaz.json`): running the same line again resumes the same job and never pays
  twice. Never delete that file and start over. A rerun at another size is refused.
- **Upload the picture alone** (a stream copy without sound) and rejoin the approved sound by packet copy after.
- **Where the files go**: the base film is the cut's `11-cut/out/<slug>-base-vNN.mp4`; the upscale is written to
  `13-final/master/out/` (git-ignored). When `OUT` is in an `out/` folder the job record goes one level up, in
  `13-final/master/<name>.topaz.json`, which git keeps; a record already beside `OUT` from an older run is still
  found and resumed.
- The key comes from `TOPAZ_API_KEY` or `ENV_FILE`; never print it, never copy the file.

Spends as worked examples (from the job records):

| Film | Frames | To | Billed |
|---|---|---|---|
| film 1 "Arch, by the Way" | 5,847 at 30 fps | 1920x1080 | 41 credits (estimate 41 to 46), plus a 3-credit test |
| film 3 "Five Percent (Still Mine)" | 4,599 at 24 fps | 1920x1080 | 32 (estimate 32 to 36) |
| film 2 "Please Approve" | 3,624 at 24 fps | 1920x1080 | 27: 25 for the film, 2 for a 177-frame patch after a re-cut |
| film 4 | 4,771 at 24 fps | 3840x2160 | 132 (estimate 132 to 146) |

When the cut changes after an upscale, upscale only the new frames (film 2's patch: 93 new frames, sent with
handles as one 177-frame clip, every other frame copied from the old upscale). Detail: `references/upscale.md`.

## 4. The check

```bash
uv run --script scripts/upscale_check.py 11-cut/out/<slug>-base-vNN.mp4 13-final/master/out/<slug>-base-vNN-4k.mov \
  --report 13-final/master/<slug>-base-vNN-4k.check.json
```

It compares the result with its source on the luma plane as coded:

- **frame count** equal, and each tested frame closer to its own source frame than to its neighbours;
- **sub-pixel shift** against a plain Lanczos enlargement, with limits in source pixels so they hold at 1.5x and
  3x (median within 0.227, 95% within 0.533 source px); flat frames are left out;
- **repeated frames** still repeat (24 fps takes in a 30 fps film repeat every fifth frame);
- **levels**: the mean luma difference and the fitted line, with the filter that undoes it; the black level on
  frames that are black in the source.

**The luma offset is measured per film** and undone with a base filter taken from that film's own report: film 1
came back 1.44 codes low, film 3 1.278, film 4 0.88. **Never reuse another film's number.** After the filter,
check that black is still 16 (film 2's linear undo lifted it to 18; the report's keep-black form fixes that).
Leaving a small offset is the director's choice (film 4 left its 0.88), recorded in `FINAL.md`.

**A failing check goes to the director**, never past them. Film 4's check failed on one frame, the black last
frame of the fade, where alignment means nothing; the director accepted the 4K as it was, and the acceptance is
written in `FINAL.md`. Keep the report in `13-final/master/` beside the job record.

## 5. The 4K master and the upload file

| File | What | Example |
|---|---|---|
| Master (mezzanine) | ProRes 422 HQ, the approved sound | film 4: 3840x2160, 24 fps, 19.0 GB |
| Upload file | H.264 High 4:2:0, BT.709 tags written in, AAC 48 kHz, faststart | film 4: 536 MB for 3:18.8 |

- **Write the BT.709 tags in the upload encode and check them.** Film 4's Topaz ProRes came back tagged bt470bg
  with primaries and transfer unknown; on ffmpeg n9.1 the output options alone left two tags unknown in a test.
  Use `setparams` or the `h264_metadata` filter (both lines in `references/master.md`). Tag; do not convert.
- **Loudness**: the approved mix, not normalised again without the director's yes (film 3: -15.0 LUFS, the same
  as its 720p preview).
- **Frame count equal to the approved cut**, durations within a frame, one audio stream.
- **A black-region scan**: no black stretch the cut does not have, none of the cut's missing.
- **Captions** as VTT and SRT beside the upload file in `13-final/master/out/` (`film-text` makes them).

```bash
M=13-final/master
python3 scripts/check_master.py $M/out/<slug>-4k-master-vNN.mov --kind master --size 4k --ref 11-cut/out/<slug>-cut-vNN.mp4
python3 scripts/check_master.py $M/out/<slug>-4k-upload-vNN.mp4 --size 4k --ref 11-cut/out/<slug>-cut-vNN.mp4 \
  --loudness --black-scan --black-frame 0 --captions $M/out/<slug>.en.vtt --json $M/<slug>-4k-upload-vNN.check.json
```

Then look at the file itself: one frame per bar on contact sheets and full-size frames of every card, title and
covered screen. Record both hashes in `13-final/master/SHA256SUMS` and, with the encode line, in `FINAL.md`.

**X**: the size and length X accepts on the day are not recorded. If X refuses the 4K file, make a separate X
encode from the same master, check it the same way, and record it in `FINAL.md`. Never trim the film to fit.

Detail: `references/master.md`.

## 6. The recipe and the production journal

Made when the film is final, in the format the director approved on film 2 and used on films 1 to 5:

- `13-final/recipe/<slug>-recipe.html` and `.pdf` (under 7.5 MB): **1** cover with a still, **2** overview with the
  pipeline diagram and the tools table, **3** writing, **4** look development, **5** video, **6** lip sync (or the
  code build), **7** edit and graphics, **8** hand fixes, **9** shot table of the final cut with thumbnails,
  **10** learnings.
- `13-final/recipe/<slug>-production-journal.html` and `.pdf` (under 7.9 MB), plus `13-final/PRODUCTION-JOURNAL.md`: numbered
  steps each with its tool, the tools table, what was fixed by hand, learnings.

Rules:

- plain factual English, no marketing words, **no em-dashes**;
- **only facts from the project's files**; "not recorded" where a fact is missing;
- prompts verbatim; spend only from the provider's record; credits in `film-text`'s wording;
- no keys, no emails, no paths outside the repository;
- images JPEG, at most 1200 px wide, in `13-final/recipe/img/` (the one place outside `out/` that git keeps images);
- **HTML first, PDF from headless Chromium, then look at the rendered pages.**

```bash
R=13-final/recipe
python3 scripts/check_recipe.py $R --slug <slug> --no-pdf               # while writing (the folder is the default)
scripts/build_pdf.sh $R/<slug>-recipe.html $R/<slug>-recipe.pdf --pages <scratch>/recipe-pages
scripts/build_pdf.sh $R/<slug>-production-journal.html $R/<slug>-production-journal.pdf --pages <scratch>/journal-pages
python3 scripts/check_recipe.py $R --slug <slug> --journal-md 13-final/PRODUCTION-JOURNAL.md
```

The checker catches what a script can (em-dashes, home paths, emails, missing sections, PNG or oversized images,
PDF sizes); run on films 1 to 5 it found two oversized images and a journal without its tools table. It cannot
check that a fact is true: read every claim against its file. Variants (lip sync tested and not used, no lip
sync, code only, mixed): `references/recipe-format.md`. Journal detail: `references/journal-format.md`.

## 7. Hand-off

When the master, the upload file, `FINAL.md`, the recipe and the journal pass:

- **`film-launch`** builds the publication package for YouTube and X from the upload file and `FINAL.md`
  (titles, description, chapters, thumbnails, the film's posts as drafts). It checks the upload file again
  (`film-launch/scripts/check_upload.py`) before any text describes it.
- **`film-publish`** shows the finish files on the release page (`finish` in its data file).
- **`film-shorts`** starts only now: Shorts are cut from the approved 4K film, picture and sound.
- **The social folder** (outside the repository, named under `external` in `project.json`): hard-link every file
  that will be posted (the film, captions, thumbnails, the recipe and journal PDFs if posted) into it, never copy,
  and record each link in `15-buffer/links.json` (`film-shorts/references/delivery.md`).
- Ask C11 (`film-director`): "Approve the package? Release slot?"

## Order of work

1. "Final" at C10; write `13-final/FINAL.md`; checkpoint the source.
2. `upscale.sh dry` and `estimate`; ask for the yes with the number.
3. `upscale.sh run` with `MAX_CREDITS`; `upscale_check.py`; rejoin the sound.
4. The overlay and the code segments at the master size (`film-graphics`, `film-code`); composite.
5. The master and the upload file; `check_master.py` on both; look at the file.
6. The recipe and the journal in `13-final/recipe/`; `build_pdf.sh`; `check_recipe.py`; look at every page.
7. Fill `FINAL.md`; hard-link into the social folder; run film-project's `check_layout.py`; hand off; C11.

## Files in this skill

- `references/upscale.md`: Topaz in full: order of work, the tool, spending rules, the runs so far, the check
  and its limits, the luma undo and keep-black, audio, the patch method, archive.
- `references/paths.md`: generated, code-made and graphics; films 1 and 3 against film 4; all code; the mixed
  plan (untested).
- `references/master.md`: the mezzanine master, the upload encode lines, colour tags, loudness, the checks, X,
  disk.
- `references/recipe-format.md`: the ten sections, variants, rules, building and looking.
- `references/journal-format.md`: the journal's parts, the Markdown file, rules, building.
- `templates/recipe.html.tmpl`, `templates/production-journal.html.tmpl`: film 2's structure and CSS, no
  content.
- `templates/PRODUCTION-JOURNAL.md.tmpl`: the Markdown journal.
- `scripts/upscale.sh`: the Topaz runner (dry, status, balance, estimate, run) with the spend guard and resume.
- `scripts/upscale_check.py`: the frame-for-frame check at any factor (uv: numpy, OpenCV).
- `scripts/check_master.py`: size, fps, frames, durations, audio, colour tags, faststart, loudness, black,
  black scan, captions (standard library, ffprobe and ffmpeg).
- `scripts/build_pdf.sh`: headless Chromium print to PDF, size against the limit, page images to look at.
- `scripts/check_recipe.py`: the recipe and journal checker (standard library).

Every script has `--help`. All were tested on synthetic files in November 2026; `upscale.sh` was tested only in
its offline and refusing paths (no job was submitted while writing this skill).

## Related skills

`film-director` (C10 and C11, `FINAL.md` template, spending), `film-conform` (the edit data the 4K conform
reads), `film-graphics` (the overlay re-rendered at the master size, the base filter at export), `film-code`
(native 4K for code-made picture, frame manifests), `film-text` (caption files, the credits wording),
`film-launch` (the publication package), `film-publish` (the release page), `film-shorts` (Shorts after the 4K,
the social folder), `film-project` (checkpoints, layout, gates G10 and G11).
