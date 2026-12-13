"""claudia-kit: the method behind the lip-synced Claudia music videos, as small command-line stages.

  lyric      score lyric lines on a 4/4 grid and rank rewrites
  songmap    beat map, hits, voiced phrases and the line table from the song and its stems
  frames     offline inspection of legacy still requests only
  shotbook   the shot book -> gated vocal windows, prompts (Seedance 2.5, or a first-frame model) and job files; lint
  run        submit one approved video job. Historical adapters include Seedance 2.5 (Replicate or Higgsfield) or a first-frame model such as Grok Imagine Video
             1.5 (OpenRouter), with a ledger and a spending cap
  sync       place each take on the song: DTW on its soundtrack, or her lips when it has none or never heard the song
  cut        render the film, review sheets, the flash check and an audit

Run any stage as `python3 -m claudia_kit <stage> --help`.
"""
__version__ = "0.2.0"
STAGES = ("lyric", "songmap", "frames", "shotbook", "run", "sync", "cut")
