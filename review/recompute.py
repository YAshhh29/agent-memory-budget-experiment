"""Recompute the headline numbers from the raw run files, independently of analyze.py.

Adds a 95% Wilson interval to every percentage, so small samples read as small.
Run from this folder:  python recompute.py
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "phase2_3" / "results"
HIDDEN = {f"F{i:02d}" for i in range(13)}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for k successes out of n, as percentages."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (100 * max(0.0, centre - half), 100 * min(1.0, centre + half))


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (RESULTS / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def pct(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k:>3}/{n:<3} {100 * k / n:5.1f}%  [{lo:4.1f}-{hi:5.1f}]"


def main() -> None:
    runs = load("phase2_runs.jsonl") + load("phase3_runs.jsonl")
    errors = [r for r in runs if r.get("error")]
    print(f"runs: {len(runs)}  with error: {len(errors)}\n")
    by = defaultdict(list)
    for r in runs:
        group = "hidden" if r["fact"] in HIDDEN else "visible"
        by[(r["arm"], group)].append(r)
        by[(r["arm"], "all")].append(r)
    print(f"{'arm':18} {'facts':7} {'correct (95% CI)':28} {'looked up':28} {'confident wrong':28}")
    arms = sorted({a for a, _ in by}, key=lambda a: [
        "no_memory", "default", "default_nudged", "asked_in_question", "full_notebook",
        "llama_default", "summary", "pinned", "oracle"].index(a))
    for arm in arms:
        for group in ("all", "visible", "hidden"):
            rs = by[(arm, group)]
            n = len(rs)
            correct = sum(r["correct"] for r in rs)
            looked = sum(r["looked_up"] for r in rs)
            confident_wrong = sum((not r["correct"]) and (not r["admits_unknown"]) for r in rs)
            print(f"{arm:18} {group:7} {pct(correct, n):28} {pct(looked, n):28} {pct(confident_wrong, n):28}")
        print()
    # Per-fact view for the arms the post leans on.
    for arm in ("llama_default", "pinned", "asked_in_question"):
        misses = defaultdict(int)
        for r in by[(arm, "all")]:
            if not r["correct"]:
                misses[r["fact"]] += 1
        print(f"{arm} misses by fact: {dict(sorted(misses.items()))}")


if __name__ == "__main__":
    main()
