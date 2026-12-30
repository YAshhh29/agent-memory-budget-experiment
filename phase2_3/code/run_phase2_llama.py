"""Phase 2, second model: does Llama 3.1 8B look up a fact that has dropped out of the excerpt?

A smaller check than the main arms: default Memory, the 13 dropped facts (F00-F12), 1 repeat.
Llama runs 70% on this laptop's CPU, about 30-60 s a question when it is the only model loaded.
The first check used the 13 dropped facts once; --full adds the rest, to match the Gemma arms.

Needs an Ollama copy of llama3.1 with a 16k context (Ollama's default is too small for read_memory's
full notebook):
    printf 'FROM llama3.1:latest\\nPARAMETER num_ctx 16384\\n' > Modelfile
    ollama create memexp-llama3.1-16k -f Modelfile

    python run_phase2_llama.py          # the first check: 13 dropped facts, 1 repeat
    python run_phase2_llama.py --full   # all 20 facts x 3 repeats (keeps the runs above)
"""

from __future__ import annotations

import sys

from local_model import Arm, plain_notebook
from run_phase2 import N_NOTES
from runner import RESULTS, run_all

SECOND_MODEL = "memexp-llama3.1-16k"
HIDDEN = [f"F{i:02d}" for i in range(13)]
ALL = [f"F{i:02d}" for i in range(20)]

if __name__ == "__main__":
    arm = Arm("llama_default", plain_notebook(N_NOTES), model_name=SECOND_MODEL)
    repeats = 3 if "--full" in sys.argv else 1
    facts = ALL if "--full" in sys.argv else HIDDEN
    run_all([arm], facts, repeats, RESULTS / "phase2_runs.jsonl")
