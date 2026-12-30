"""Replay the same 33 logged searches on two layouts of the same 200 notes, without the model.

- one_file: every note in MEMORY.md (what phases 2 and 3 used)
- split:    newest 66 notes in MEMORY.md, older ones in one file per pipeline (split_layout.py)
- what_if:  the split layout without MEMORY.md, which the model is already shown whole

The queries are the ones Gemma wrote in the asked_in_question arm on dropped facts. For each, the
library's own lexical_search runs with Memory's default bounds, and we check whether the fact is
in what search returns: anywhere in the result, and in the top-ranked file.

    python replay_searches_split.py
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
from split_layout import split_notebook


def logged_queries() -> list[tuple[str, int, str]]:
    out = []
    for line in (RESULTS / "phase2_runs.jsonl").read_text(encoding="utf-8").splitlines():
        run = json.loads(line)
        if run["arm"] != "asked_in_question" or run["fact"] >= "F13":
            continue
        for call in run["lookup_calls"]:
            if call.startswith("search_memory("):
                out.append((run["fact"], run["repeat"], json.loads(call[len("search_memory(") : -1])["query"]))
    return out


def search(files: dict[str, str], query: str):
    d = Memory(InMemoryMemoryStore())
    return asyncio.run(lexical_search(
        sorted(files.items()), query, limit=d.max_search_results,
        max_files=d.max_search_files, max_chars=d.max_search_result_chars,
    ))


def main() -> None:
    notebook = plain_notebook(N_NOTES)
    split = split_notebook(notebook)
    # What-if, not a proposal: leave out the file the model is already shown whole.
    unseen = {path: text for path, text in split.items() if path != "main/MEMORY.md"}
    layouts = {"one_file": {"main/MEMORY.md": notebook}, "split": split, "what_if": unseen}
    queries = logged_queries()
    lines = []
    totals = {name: [0, 0] for name in layouts}  # [fact anywhere in result, fact in top file]
    for fact, repeat, query in queries:
        row = [f"{fact} r{repeat}"]
        for name, files in layouts.items():
            result = search(files, query)
            anywhere = any(has_fact(m.snippet, fact) for m in result.matches)
            top = bool(result.matches) and has_fact(result.matches[0].snippet, fact)
            totals[name][0] += anywhere
            totals[name][1] += top
            top_path = result.matches[0].path.removeprefix("main/") if result.matches else "-"
            row.append(f"{name}: {'HIT ' if anywhere else 'miss'} top={top_path:21}")
        lines.append("  ".join(row) + f"  query={query!r}")
    summary = [f"searches on dropped facts: {len(queries)} (queries written by Gemma, replayed without the model)"]
    for name, (anywhere, top) in totals.items():
        summary.append(f"{name:9} fact in the result: {anywhere:2}/{len(queries)}   fact in the top file: {top:2}/{len(queries)}")
    text = "\n".join(summary) + "\n\n" + "\n".join(lines) + "\n"
    (RESULTS / "search_replay_split.txt").write_text(text, encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
