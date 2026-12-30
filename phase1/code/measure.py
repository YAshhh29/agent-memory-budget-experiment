"""Measure which notebook lines and planted facts reach the model.

For each notebook size and each ``max_tokens`` budget, run a real ``Memory``
capability against a fake model and record what was injected. Writes
``results.csv`` (realistic ~105-char notes) and ``results_short.csv`` (~20 chars),
then finds the notebook size at which ``write_memory`` starts refusing new notes.

    $PY measure.py
"""

from __future__ import annotations

import csv
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from notebook import make_notebook
from probe import NOTEBOOK_HEADING, append_note, injected_memory, was_refused

SIZES = [50, 100, 200, 400, 600, 800]
BUDGETS = [2_000, 4_000, 8_000]
MAX_LINES = 200  # the Memory default; kept explicit so the CSV says what was tested
MAX_MEMORY_SIZE = 65_536  # the Memory default: per-file read and write limit, in characters
RESULTS = Path(__file__).parent.parent / "results"  # phase1/results/
DROPPED = re.compile(r"^\.\.\. \[(\d+) earlier lines; use .*\] \.\.\.$")
TRUNCATED = "... [notebook exceeds `max_memory_size`; bounded prefix shown] ..."
MARKER = re.compile(r"\[(F\d\d)\]")
TODAYS_NOTE = "2026-11-30: orders_daily finished on time, row count normal, nothing to report"


@dataclass
class Row:
    style: str
    n_lines: int
    notebook_chars: int
    max_tokens: int
    lines_in: int
    facts_in: int
    chars: int
    oldest_line_in: int
    newest_line_in: int
    dropped: int
    file_truncated: bool
    binding: str
    facts_seen: str


def notebook_lines_in(injection: str) -> tuple[list[str], int, bool]:
    """Split the injected text into the notebook lines it shows, the dropped count, and the truncation flag."""
    section = injection.split(NOTEBOOK_HEADING + "\n\n", 1)[1]
    # Drop the closing tag the capability wraps around it: `</memory>` up to harness 0.78,
    # `</pyai:data>` from 1.0 (memory became keyed state).
    for closing in ("\n</memory>", "\n</pyai:data>"):
        section = section.split(closing, 1)[0]
    section = section.split("\n\n### ", 1)[0]  # stop before "### Other memory files", if any
    lines = section.splitlines()
    dropped = 0
    if lines and (m := DROPPED.match(lines[0])):
        dropped = int(m.group(1))
        lines = lines[1:]
    truncated = bool(lines) and lines[-1] == TRUNCATED
    if truncated:
        lines = lines[:-1]
    return lines, dropped, truncated


def locate(shown: list[str], all_lines: list[str], truncated: bool) -> int:
    """0-based index where the shown run starts in the notebook. Checks it really is one contiguous run.

    When the file was truncated, its last shown line may be cut mid-line, so only its start must match.
    """
    if not shown:
        return len(all_lines)
    whole, last = shown[:-1], shown[-1]
    for start in range(len(all_lines) - len(shown), -1, -1):
        candidate = all_lines[start : start + len(shown)]
        if candidate[:-1] == whole and (candidate[-1] == last or (truncated and candidate[-1].startswith(last))):
            return start
    raise AssertionError("injected lines are not a contiguous run of the notebook")


def measure_one(style: str, n_lines: int, max_tokens: int, seed: int = 0) -> Row:
    text, _ = make_notebook(n_lines, seed=seed, short=(style == "short"))
    injection = injected_memory(text, max_tokens=max_tokens, max_lines=MAX_LINES)
    shown, dropped, truncated = notebook_lines_in(injection)

    all_lines = text.splitlines()
    start = locate(shown, all_lines, truncated)
    assert truncated == (len(text) > MAX_MEMORY_SIZE)
    if not truncated:
        # A file within max_memory_size is shown as its newest lines, with an exact dropped count.
        assert start + len(shown) == n_lines
        assert dropped + len(shown) == n_lines

    seen = sorted(set(MARKER.findall("\n".join(shown))))
    if len(shown) == n_lines:
        binding = "none"
    elif truncated:
        binding = "max_memory_size"
    elif len(shown) == MAX_LINES:
        binding = "max_lines"
    else:
        binding = "max_tokens"
    return Row(
        style=style,
        n_lines=n_lines,
        notebook_chars=len(text),
        max_tokens=max_tokens,
        lines_in=len(shown),
        facts_in=len(seen),
        chars=len(injection),
        oldest_line_in=start + 1,
        newest_line_in=start + len(shown),
        dropped=dropped,
        file_truncated=truncated,
        binding=binding,
        facts_seen=" ".join(seen),
    )


def write_ceiling(seed: int = 0) -> tuple[int, str]:
    """Smallest realistic notebook (in lines) at which write_memory refuses to append today's note."""
    lo, hi = 1, 2_000  # appending works at lo lines and is refused at hi lines
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if not was_refused(append_note(make_notebook(max(mid, 20), seed=seed)[0], TODAYS_NOTE)):
            lo = mid
        else:
            hi = mid
    return hi, append_note(make_notebook(hi, seed=seed)[0], TODAYS_NOTE)


def main() -> None:
    for style, filename in [("realistic", "results.csv"), ("short", "results_short.csv")]:
        rows = [measure_one(style, n, budget) for budget in BUDGETS for n in SIZES]
        with open(RESULTS / filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(asdict(rows[0])))
            writer.writeheader()
            writer.writerows(asdict(r) for r in rows)
        print(f"\n{filename}")
        print(f"{'n':>5} {'nb_chars':>8} {'budget':>6} {'lines_in':>8} {'facts':>5} {'chars':>6} {'shown':>9}  binding")
        for r in rows:
            print(
                f"{r.n_lines:>5} {r.notebook_chars:>8} {r.max_tokens:>6} {r.lines_in:>8} {r.facts_in:>5} "
                f"{r.chars:>6} {r.oldest_line_in:>4}-{r.newest_line_in:<4}  {r.binding}"
            )

    lines, answer = write_ceiling()
    print(f"\nwrite_memory first refuses to append at {lines} realistic lines:\n  {answer[:220]}")
    (RESULTS / "write_ceiling.txt").write_text(f"{lines}\n{answer}\n")


if __name__ == "__main__":
    main()
