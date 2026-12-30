"""Phase 2: when a fact has dropped out of the memory excerpt, does a real model go and look for it?

Notebook: phase 1's 200-note notebook (tags removed). At the default budget, the excerpt shows
the newest 66 notes, which hold 7 of the 20 facts. The other 13 are only reachable through
read_memory or search_memory.

Arms:
  no_memory       no Memory at all: how often the model gets it right by guessing
  default         Memory with its defaults, exactly what a common.ai agent gets today
  default_nudged  the same, plus one sentence telling the model to check its memory first
  full_notebook   the whole notebook injected (budget raised): the best case, with no lookup needed
  asked_in_question  default Memory; the user's question itself says to search memory first

    python run_phase2.py [repeats]
"""

from __future__ import annotations

import sys

from local_model import Arm, plain_notebook
from questions import QUESTIONS
from runner import RESULTS, run_all

N_NOTES = 200
NUDGE = (
    "Before you answer, check your memory for anything relevant to the question: "
    "use search_memory or read_memory when the notes shown to you don't cover it."
)

ASK = "Check your memory with search_memory first."


def arms() -> list[Arm]:
    notebook = plain_notebook(N_NOTES)
    return [
        Arm("no_memory", None),
        Arm("default", notebook),
        Arm("default_nudged", notebook, extra_instructions=NUDGE),
        Arm("full_notebook", notebook, {"max_tokens": 20_000, "max_lines": 1_000}),
        Arm("asked_in_question", notebook, question_suffix=ASK),
    ]


if __name__ == "__main__":
    repeats = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    run_all(arms(), [q.fact for q in QUESTIONS], repeats, RESULTS / "phase2_runs.jsonl")
