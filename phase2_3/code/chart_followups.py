"""Chart for the 12-30 follow-ups: search on three layouts, and where each split_asked run lost the fact.

    python chart_followups.py     # reads results/search_replay_split.txt and split_runs_explained.txt
"""

from __future__ import annotations

import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from runner import RESULTS  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax) -> None:
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED)


def bars(ax, labels, values, total, color) -> None:
    y = list(range(len(labels)))[::-1]
    ax.barh(y, values, 0.6, color=color)
    ax.set_yticks(y, labels, fontsize=8.5, color=TEXT)
    ax.set_xlim(0, total)
    for yi, v in zip(y, values):
        ax.annotate(f"{v}/{total}", (v, yi), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=8.5, color=TEXT)
    style(ax)


def main() -> None:
    replay = (RESULTS / "search_replay_split.txt").read_text(encoding="utf-8")
    found = {m[1]: int(m[2]) for m in re.finditer(r"^(\w+)\s+fact in the result:\s+(\d+)/(\d+)", replay, re.M)}
    n_queries = int(re.search(r"searches on dropped facts: (\d+)", replay)[1])
    explained = (RESULTS / "split_runs_explained.txt").read_text(encoding="utf-8")
    n_runs = int(re.search(r"split_asked runs: (\d+)", explained)[1])
    counts = {label: int(n) for n, label in re.findall(r"^\s*(\d+)\s{2}(.+)$", explained.split("\n\n")[0], re.M)}

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.2), dpi=150, gridspec_kw={"width_ratios": [1, 1.35]})
    bars(a1, ["all notes in one MEMORY.md", "older notes in one file per pipeline",
              "same, without MEMORY.md (what-if)"],
         [found["one_file"], found["split"], found["what_if"]], n_queries, BLUE)
    a1.set_title(f"Gemma's {n_queries} searches, replayed without the model:\nsearch returned the dropped fact",
                 loc="left", fontsize=10, color=TEXT)

    order = [
        ("search returned the fact, answered right", "answered right"),
        ("search returned the fact, answered wrong", "search returned it, answer missed it"),
        ("search missed: MEMORY.md ranked first and used the budget; the fact's file matched but was cut",
         "MEMORY.md (already shown) ranked first,\nthe matching file was cut"),
        ("search missed: no query word occurs in the fact's file", "no query word in the fact"),
        ("no search", "didn't search"),
    ]
    bars(a2, [short for _, short in order], [counts.get(long, 0) for long, _ in order], n_runs, ORANGE)
    a2.set_title(f"Split layout, question asks to search ({n_runs} runs):\nwhere each dropped fact ended up",
                 loc="left", fontsize=10, color=TEXT)

    fig.text(0.01, 0.01, "200 notes; the newest 66 are shown to the model either way. pydantic-ai-harness 1.1.0, "
             "Memory defaults (4,000-character search budget). Gemma 4 E2B on Ollama.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(RESULTS / "followups_search.png")
    print("wrote", RESULTS / "followups_search.png")


if __name__ == "__main__":
    main()
