"""Phase 3: which way of fitting the notebook into the budget keeps the most facts per token,
and which one lets the model answer correctly?

Step 1 (text): for the 200- and 600-note notebooks, build all four versions, save them to
results/notebooks/, check that the default Memory shows each one whole, and count the facts it
holds (facts_in: all of a fact's keys on one line).

Step 2 (answers): for the 200-note notebook, put each version in Memory and ask the same 20
questions as phase 2. "newest" is phase 2's "default" arm already, so it isn't asked again.

    python run_phase3.py text          # step 1 only
    python run_phase3.py answers [3]   # step 2, with N repeats
"""

from __future__ import annotations

import json
import sys

from consolidate import LIMIT, newest, oracle, pinned, summary
from local_model import Arm, plain_notebook
from probe import injected_memory
from questions import QUESTIONS, facts_in
from runner import RESULTS, run_all

SIZES = [200, 600]
NOTEBOOKS = RESULTS / "notebooks"
STRATEGIES = ["newest", "summary", "pinned", "oracle"]


def build(n: int, strategy: str) -> tuple[str, dict]:
    lines = plain_notebook(n).splitlines()
    if strategy == "newest":
        return "\n".join(newest(lines, LIMIT)), {}
    if strategy == "summary":
        return summary(lines)
    if strategy == "pinned":
        return pinned(lines)
    return oracle(lines)


def step_text() -> None:
    NOTEBOOKS.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in SIZES:
        for strategy in STRATEGIES:
            path = NOTEBOOKS / f"{strategy}_{n}.md"
            if path.exists():  # model-made versions are expensive and random: build once, then reuse
                text, info = path.read_text(encoding="utf-8"), json.loads(path.with_suffix(".json").read_text())
            else:
                text, info = build(n, strategy)
                path.write_text(text, encoding="utf-8")
                path.with_suffix(".json").write_text(json.dumps(info, indent=2))
            shown = injected_memory(text)
            whole = "earlier lines" not in shown and "bounded prefix" not in shown
            found = facts_in(text)
            row = {"n_notes": n, "strategy": strategy, "chars": len(text), "approx_tokens": len(text) // 4,
                   "shown_whole": whole, "facts_kept": len(found),
                   "facts_per_1k_tokens": round(len(found) / (len(text) / 4) * 1000, 2),
                   "facts": " ".join(found), **{f"info_{k}": v for k, v in info.items()}}
            rows.append(row)
            print(f"{n:4} {strategy:8} chars={len(text):5} whole={whole} facts={len(found):2} {info}", flush=True)
    (RESULTS / "phase3_text.json").write_text(json.dumps(rows, indent=2))


def step_answers(repeats: int) -> None:
    arms = [Arm(s, (NOTEBOOKS / f"{s}_200.md").read_text(encoding="utf-8")) for s in ("summary", "pinned", "oracle")]
    run_all(arms, [q.fact for q in QUESTIONS], repeats, RESULTS / "phase3_runs.jsonl")


if __name__ == "__main__":
    if sys.argv[1] == "text":
        step_text()
    else:
        step_answers(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
