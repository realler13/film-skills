#!/usr/bin/env python3
"""lyric_score.py: score lyric lines for singability before a song is made.

A thin wrapper over the lyric module of the Claudia kit (adapted from the Claudia kit, MIT,
claudia.gallery). The module is beside this file as claudia_kit_lyric.py, with its
licence in LICENSE-claudia-kit.txt. Standard library only.

  lyric_score.py score LYRIC.txt [--section NAME] [--mode sung|spoken|chant] [--bpm 120] [--grid]
  lyric_score.py line "a line of lyric" [--mode sung|spoken|chant] [--grid] [--bpm 120]
  lyric_score.py rewrite-loop LYRIC.txt --line N [--candidates FILE | --llm-cmd CMD]
                 [--rounds 3] [--n 6] [--keep 3] [--rhyme "partner line"] [--mode ...] [--prompt]
  lyric_score.py fetch-dict
  lyric_score.py --dict PATH score LYRIC.txt        a CMUdict file somewhere else

What you get
  score         per line: a score, groove, syllables, seconds at the song service's pace, bars, and
                what is wrong (a stress on a weak slot, a long run without a breath, digits, an
                acronym, a rare word that will be misheard). Per section and for the song:
                SCANSION and ASSONANCE, 0 to 100. Writes nothing.
  line          the same for one line.
  rewrite-loop  ranks rewrites of line N (counted through the whole file) and prints a table. With --llm-cmd use --prompt
                to print the next prompt too. Candidates come from a file, one per line, or from any
                command that reads a prompt on stdin and prints candidates (--llm-cmd). The scorer
                ranks; a person still chooses, and the song is still picked by ear.
  fetch-dict    downloads CMUdict and its licence into the local cache (respects $XDG_CACHE_HOME).

Layout (film-project, references/layout.md): a lyric draft is 02-treatment/words/lyrics-vNN.md; the lyric as
sung on the chosen take is 01-song/lyrics.md. Keep candidate files in scratch outside the project.

The lyric file is the song service's lyrics field, every line as sung, repeats written out.
[Section - description] headers set the delivery (chant, shout, sung, spoken, rap, whisper, chorus and
hook are recognised); words in (parentheses) are backing voices; # lines are comments. A pron.json
beside it adds pronunciations in ARPAbet: {"word": "W ER1 D"}.

Limits
  English only: stresses come from CMUdict. Without the dictionary every stress is guessed from
  spelling and the scores mean little: run fetch-dict once (it needs the network).
  The syllable rates were measured on one take from one song service: about 3.3 syllables a second
  spoken, 2.9 sung, 3.0 chanted. Treat seconds and bars as estimates.
  A score does not replace hearing it. Make a take.
"""
import importlib.util
import pathlib
import sys

sys.dont_write_bytecode = True   # "Writes nothing": not even __pycache__ inside the skill folder

HERE = pathlib.Path(__file__).resolve().parent


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__.strip())
        return 0
    path = HERE / 'claudia_kit_lyric.py'
    if not path.exists():
        print(f'lyric_score: {path.name} is missing from {HERE}; it ships beside this file', file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location('claudia_kit_lyric', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.argv[0] = 'lyric_score.py'
    return module.main(argv) or 0


if __name__ == '__main__':
    sys.exit(main())
