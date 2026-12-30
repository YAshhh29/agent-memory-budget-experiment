"""Draw facts_vs_size.png from results.csv: planted facts the model sees vs notebook size."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).parent.parent / "results"  # phase1/results/
# Categorical slots 1-3 of the validated default palette, in fixed order.
COLORS = {2_000: "#257de0", 4_000: "#f47230", 8_000: "#00b894"}
TEXT, MUTED, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"


def main() -> None:
    reachable: dict[int, list[tuple[int, int]]] = defaultdict(list)
    over_limit: dict[int, list[tuple[int, int]]] = defaultdict(list)
    with open(RESULTS / "results.csv") as f:
        for row in csv.DictReader(f):
            point = (int(row["n_lines"]), int(row["facts_in"]))
            target = over_limit if row["file_truncated"] == "True" else reachable
            target[int(row["max_tokens"])].append(point)
    ceiling = int((RESULTS / "write_ceiling.txt").read_text().splitlines()[0])

    fig, ax = plt.subplots(figsize=(8.5, 5), dpi=150)
    ax.axhline(20, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(47, 20.5, "all 20 planted facts", color=MUTED, fontsize=8.5)
    ax.axvline(ceiling, color=MUTED, linewidth=1, linestyle=(0, (2, 3)))
    ax.text(
        ceiling * 1.03, 17.2, f"{ceiling} notes = 64 KiB:\nwrite_memory refuses\nnew notes from here",
        color=MUTED, fontsize=8, va="top",
    )

    for budget in sorted(reachable):
        xs, ys = zip(*sorted(reachable[budget]))
        ax.plot(xs, ys, color=COLORS[budget], linewidth=2, marker="o", markersize=6,
                markeredgecolor=SURFACE, markeredgewidth=1.5, label=f"max_tokens = {budget:,}", zorder=3)
        ax.annotate(f"{ys[-1]}/20", xy=(xs[-1], ys[-1]), xytext=(-8, 7), textcoords="offset points",
                    ha="right", fontsize=8.5, color=TEXT)
        for x, y in over_limit.get(budget, []):
            ax.plot([x], [y], marker="o", markersize=7, markerfacecolor=SURFACE,
                    markeredgecolor=COLORS[budget], markeredgewidth=2, linestyle="none", zorder=3)
    ax.text(800, 6.3, "file edited past\n64 KiB outside\nthe agent:\nnewest notes hidden",
            color=MUTED, fontsize=7.5, ha="center", va="bottom")

    ax.set_xscale("log", base=2)
    ax.set_xticks([50, 100, 200, 400, 600, 800], labels=["50", "100", "200", "400", "600", "800"])
    ax.minorticks_off()
    ax.set_xlim(44, 1000)
    ax.set_ylim(0, 22)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_xlabel("Notebook size (notes in MEMORY.md)", color=TEXT)
    ax.set_ylabel("Planted facts the model sees (of 20)", color=TEXT)
    ax.set_title(
        "Agent memory keeps the newest notes: older facts fall out of the prompt\n"
        "long before the notebook is full",
        loc="left", fontsize=11, color=TEXT,
    )
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.legend(frameon=False, loc="lower left", fontsize=8.5)
    fig.text(
        0.01, 0.01,
        "pydantic-ai-harness 0.78 Memory defaults (max_lines=200, max_memory_size=65,536). "
        "60 days of triage notes, ~105 chars each, 20 facts spread evenly.",
        fontsize=7, color=MUTED,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(RESULTS / "facts_vs_size.png")
    print("wrote", RESULTS / "facts_vs_size.png")


if __name__ == "__main__":
    main()
