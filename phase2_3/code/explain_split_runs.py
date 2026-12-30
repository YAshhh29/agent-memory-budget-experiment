"""Explain the split_asked runs: where was each dropped fact lost, in search or in the answer?

For every split_asked run, replay the model's own search_memory queries through the library's
lexical_search on the same files, then sort the run into one of:

- search returned the fact, answered right
- search returned the fact, answered wrong (the model saw it and didn't use it)
- search missed: MEMORY.md (already shown whole) ranked first and used the result budget,
  although the fact's file matched the query
- search missed: no query word occurs in the fact's file
- no search

    python explain_split_runs.py      # writes results/split_runs_explained.txt
"""

from __future__ import annotations

import json
from collections import Counter

from local_model import plain_notebook
from questions import has_fact
from replay_searches_split import search
from run_phase2 import N_NOTES
from runner import RESULTS
from split_layout import split_notebook


def classify(run: dict, files: dict[str, str]) -> str:
    queries = [json.loads(c[len("search_memory(") : -1])["query"] for c in run["lookup_calls"]
               if c.startswith("search_memory(")]
    if not queries:
        return "no search"
    results = [search(files, q) for q in queries]
    if any(has_fact(m.snippet, run["fact"]) for res in results for m in res.matches):
        return "search returned the fact, answered right" if run["correct"] else \
               "search returned the fact, answered wrong"
    fact_file = next(p for p, t in files.items() if p != "main/MEMORY.md" and has_fact(t, run["fact"]))
    first = results[0]
    matched = sum(files[fact_file].lower().count(t) for t in queries[0].lower().split()) > 0
    if first.matches and first.matches[0].path == "main/MEMORY.md" and matched:
        return "search missed: MEMORY.md ranked first and used the budget; the fact's file matched but was cut"
    if not matched:
        return "search missed: no query word occurs in the fact's file"
    return "search missed: another file ranked first"


def main() -> None:
    files = split_notebook(plain_notebook(N_NOTES))
    runs = [json.loads(line) for line in (RESULTS / "followup_runs.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()]
    runs = [r for r in runs if r["arm"] == "split_asked"]
    counts = Counter()
    lines = []
    for run in runs:
        label = classify(run, files)
        counts[label] += 1
        lines.append(f"{run['fact']} r{run['repeat']}  {label}  calls={run['lookup_calls']}")
    summary = [f"split_asked runs: {len(runs)}"] + [f"{n:3}  {label}" for label, n in counts.most_common()]
    (RESULTS / "split_runs_explained.txt").write_text("\n".join(summary) + "\n\n" + "\n".join(lines) + "\n",
                                                       encoding="utf-8")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
