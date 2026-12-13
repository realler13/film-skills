#!/usr/bin/env python3
"""Old name of flow_prompt_check.py (Omni replaced Veo in Flow); kept so older projects' commands still run."""
import runpy
import sys
from pathlib import Path

sys.argv[0] = str(Path(__file__).with_name("flow_prompt_check.py"))
runpy.run_path(sys.argv[0], run_name="__main__")
