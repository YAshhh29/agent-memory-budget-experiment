"""Replay every search_memory call the model made in the asked_in_question arm, without the model.

For each search on a dropped fact (F00-F12), run the library's own lexical_search over the same
notebook with Memory's default bounds, and check whether the returned window holds the fact.
This separates "the model searched badly" from "search returned the wrong part of the file".

    python replay_searches.py
"""

from __future__ import annotations

import asyncio
import json

from pydantic_ai_harness import Memory
from pydantic_ai_harness.memory import InMemoryMemoryStore
from pydantic_ai_harness.memory._store import lexical_search

from local_model import plain_notebook
from questions import has_fact
from run_phase2 import N_NOTES
from runner import RESULTS


def main() -> None:
    defaults = Memory(InMemoryMemoryStore())
    notebook = plain_notebook(N_NOTES)
    lines = []
    total = hits = 0
    for line in (RESULTS / "phase2_runs.jsonl").read_text(encoding="utf-8").splitlines():
        run = json.loads(line)
        if run["arm"] != "asked_in_question" or run["fact"] >= "F13":
            continue
        for call in run["lookup_calls"]:
            if not call.startswith("search_memory("):
                continue
            query = json.loads(call[len("search_memory(") : -1])["query"]
            result = asyncio.run(lexical_search(
                [("main/MEMORY.md", notebook)], query, limit=defaults.max_search_results,
                max_files=defaults.max_search_files, max_chars=defaults.max_search_result_chars,
            ))
            window = result.matches[0].snippet if result.matches else ""
            ok = has_fact(window, run["fact"])
            total += 1
            hits += ok
            start = notebook.find(window.strip(".")[:40])
            lines.append(f"{run['fact']} r{run['repeat']} {'HIT ' if ok else 'miss'} "
                         f"window starts at char {start:>6}  query={query!r}")
    summary = (f"window = {defaults.max_search_result_chars} chars, notebook = {len(notebook)} chars\n"
               f"searches on dropped facts: {total}; window held the fact: {hits}\n")
    (RESULTS / "search_replay.txt").write_text(summary + "\n".join(lines) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
