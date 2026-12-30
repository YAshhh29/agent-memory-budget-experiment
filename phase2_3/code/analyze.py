"""Summarise phase 2 and phase 3 runs into CSVs and two charts.

    python analyze.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).resolve().parent.parent / "results"
PHASE1_CODE = Path(__file__).resolve().parents[2] / "phase1" / "code"
sys.path.insert(0, str(PHASE1_CODE))

VISIBLE = {f"F{i}" for i in range(13, 20)}  # in the default 200-note excerpt (checked in tests and run_phase2)
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def load(name: str) -> list[dict]:
    path = RESULTS / name
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return [r for r in rows if not r["error"]]


def pct(part: int, whole: int) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def summarise(rows: list[dict]) -> list[dict]:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["arm"], "visible" if r["fact"] in VISIBLE else "hidden")].append(r)
        groups[(r["arm"], "all")].append(r)
    out = []
    for (arm, group), rs in groups.items():
        looked = [r for r in rs if r["looked_up"]]
        not_looked = [r for r in rs if not r["looked_up"]]
        out.append({
            "arm": arm, "facts": group, "runs": len(rs),
            "correct_pct": pct(sum(r["correct"] for r in rs), len(rs)),
            "looked_up_pct": pct(len(looked), len(rs)),
            "correct_when_looked_pct": pct(sum(r["correct"] for r in looked), len(looked)),
            "correct_when_not_looked_pct": pct(sum(r["correct"] for r in not_looked), len(not_looked)),
            "said_unknown_pct": pct(sum(r["admits_unknown"] for r in rs), len(rs)),
            "wrong_and_not_unknown_pct": pct(sum((not r["correct"]) and not r["admits_unknown"] for r in rs), len(rs)),
            "avg_seconds": round(sum(r["seconds"] for r in rs) / len(rs), 1),
            "avg_input_tokens": round(sum(r["input_tokens"] for r in rs) / len(rs)),
        })
    order = {"no_memory": 0, "default": 1, "default_nudged": 2, "asked_in_question": 3, "full_notebook": 4,
             "llama_default": 5, "summary": 6, "pinned": 7, "oracle": 8}
    out.sort(key=lambda d: (order.get(d["arm"], 9), ["all", "visible", "hidden"].index(d["facts"])))
    return out


def write_csv(rows: list[dict], name: str) -> None:
    if rows:
        with open(RESULTS / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def style(ax) -> None:
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED)


def bar_labels(ax, bars, fmt="{:.0f}%") -> None:
    for b in bars:
        ax.annotate(fmt.format(b.get_height()), (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=TEXT)


def chart_phase2(summary: list[dict]) -> None:
    arms = ["no_memory", "default", "default_nudged", "asked_in_question", "full_notebook", "llama_default"]
    labels = ["no memory", "default\nMemory", "+ hint in\ninstructions", "+ ask in\nthe question", "whole notebook\nshown",
              "Llama 3.1 8B,\ndefault Memory"]
    get = {(d["arm"], d["facts"]): d for d in summary}
    if not all((a, "hidden") in get for a in arms):
        return
    fig, ax = plt.subplots(figsize=(10.5, 5.3), dpi=150)
    x = range(len(arms))
    w = 0.36
    vis = ax.bar([i - w / 2 - 0.01 for i in x], [get[(a, "visible")]["correct_pct"] for a in arms], w,
                 color=BLUE, label="facts in the excerpt (7)")
    hid = ax.bar([i + w / 2 + 0.01 for i in x], [get[(a, "hidden")]["correct_pct"] for a in arms], w,
                 color=ORANGE, label="facts dropped from the excerpt (13)")
    bar_labels(ax, vis)
    bar_labels(ax, hid)
    for i, a in enumerate(arms):
        if a not in ("no_memory", "full_notebook"):
            ax.annotate(f"looked up: {get[(a, 'hidden')]['looked_up_pct']:.0f}%", (i + w / 2, 104),
                        ha="center", fontsize=7.5, color=MUTED)
    ax.axvline(4.5, color=GRID, linewidth=1)
    ax.set_xticks(list(x), labels)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel("Questions answered correctly (%)", color=TEXT)
    ax.set_title("When a fact drops out of the memory excerpt, does the model go and look?",
                 loc="left", fontsize=11, color=TEXT)
    style(ax)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)
    n = get[("default", "all")]["runs"] // 20
    fig.text(0.01, 0.01, f"First five arms: Gemma 4 E2B (Q4). Last: Llama 3.1 8B (Q4). Both on Ollama, temperature 0.3. "
             f"200-note notebook, 20 questions x {n} repeats per arm. pydantic-ai-harness 0.78 Memory defaults.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(RESULTS / "phase2_lookups.png")


def chart_phase3(text_rows: list[dict], answers: dict[str, float]) -> None:
    strategies = ["newest", "summary", "pinned", "oracle"]
    labels = ["keep newest\n(today)", "plain summary", "model pins\ndurable facts", "true facts pinned\n(ceiling)"]
    kept = {(r["strategy"], r["n_notes"]): r["facts_kept"] for r in text_rows}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150)
    x = range(len(strategies))
    w = 0.36
    b1 = a1.bar([i - w / 2 - 0.01 for i in x], [kept.get((s, 200), 0) for s in strategies], w, color=BLUE, label="200-note notebook")
    b2 = a1.bar([i + w / 2 + 0.01 for i in x], [kept.get((s, 600), 0) for s in strategies], w, color=ORANGE, label="600-note notebook")
    bar_labels(a1, b1, "{:.0f}")
    bar_labels(a1, b2, "{:.0f}")
    a1.set_xticks(list(x), labels, fontsize=8)
    a1.set_ylim(0, 22)
    a1.set_yticks([0, 5, 10, 15, 20])
    a1.set_ylabel("Facts kept in the memory (of 20)", color=TEXT)
    a1.set_title("Same budget (~1,700 tokens): facts kept", loc="left", fontsize=10.5, color=TEXT)
    a1.legend(frameon=False, fontsize=8, loc="upper left")
    style(a1)
    b3 = a2.bar(list(x), [answers.get(s, 0) for s in strategies], 0.55, color=AQUA)
    bar_labels(a2, b3)
    a2.set_xticks(list(x), labels, fontsize=8)
    a2.set_ylim(0, 105)
    a2.set_yticks([0, 25, 50, 75, 100])
    a2.set_ylabel("Questions answered correctly (%)", color=TEXT)
    a2.set_title("200-note notebook: answers from the model", loc="left", fontsize=10.5, color=TEXT)
    style(a2)
    fig.text(0.01, 0.01, "Gemma 4 E2B (Q4) on Ollama builds the summary and the pinned list, and answers. Each version "
             "is at most 6,800 characters, and Memory shows it whole.", fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(RESULTS / "phase3_strategies.png")


def main() -> None:
    p2 = summarise(load("phase2_runs.jsonl"))
    write_csv(p2, "phase2_summary.csv")
    chart_phase2(p2)
    for d in p2:
        print(d)
    text_path = RESULTS / "phase3_text.json"
    if text_path.exists():
        text_rows = json.loads(text_path.read_text())
        p3 = summarise(load("phase3_runs.jsonl"))
        write_csv(p3, "phase3_summary.csv")
        answers = {d["arm"]: d["correct_pct"] for d in p3 if d["facts"] == "all"}
        default = next((d for d in p2 if d["arm"] == "default" and d["facts"] == "all"), None)
        if default:
            answers["newest"] = default["correct_pct"]
        chart_phase3(text_rows, answers)
        for d in p3:
            print(d)


if __name__ == "__main__":
    main()
