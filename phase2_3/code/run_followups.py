"""Follow-up runs from the 12-30 review, on pydantic-ai-harness 1.1.0.

    python run_followups.py spot     # default arm on 1.1.0, the 13 dropped facts x 1 (compare: 0.78, 0/39, 0 lookups)
    python run_followups.py split    # the split layout, dropped facts x 3, without and with the ask in the question

Results go to results/followup_runs.jsonl; a rerun skips runs already recorded.
"""

from __future__ import annotations

import importlib.metadata
import sys

from local_model import Arm, plain_notebook
from run_phase2 import ASK, N_NOTES
from runner import RESULTS, run_all
from split_layout import split_notebook

HIDDEN = [f"F{i:02d}" for i in range(13)]
OUT = RESULTS / "followup_runs.jsonl"


def arms(step: str) -> tuple[list[Arm], int]:
    notebook = plain_notebook(N_NOTES)
    if step == "spot":
        return [Arm("default_v110", notebook)], 1
    files = split_notebook(notebook)
    newest = files.pop("main/MEMORY.md")
    return [
        Arm("split_default", newest, extra_files=files),
        Arm("split_asked", newest, extra_files=files, question_suffix=ASK),
    ], 3


def main() -> None:
    step = sys.argv[1]
    print("pydantic-ai-harness", importlib.metadata.version("pydantic-ai-harness"))
    chosen, repeats = arms(step)
    run_all(chosen, HIDDEN, repeats, OUT)


if __name__ == "__main__":
    main()
