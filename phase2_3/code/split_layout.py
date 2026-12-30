"""Split the 200-note notebook into small topic files, the layout search_memory is built for.

`MEMORY.md` keeps the newest notes (what the model is shown anyway). Every older note moves to
one file per pipeline, named after it (`orders_daily.md`, ...), by the first pipeline name in the
line; a note that names no pipeline goes to `general.md`. The rule is mechanical and knows
nothing about the planted facts, like a simple archiving step would.

    from split_layout import split_notebook
    files = split_notebook(plain_notebook(200))   # {"main/MEMORY.md": ..., "main/orders_daily.md": ..., ...}
"""

from __future__ import annotations

import sys
from pathlib import Path

PHASE1_CODE = Path(__file__).resolve().parents[2] / "phase1" / "code"
sys.path.insert(0, str(PHASE1_CODE))
from notebook import PIPELINES  # noqa: E402

KEEP_NEWEST = 66  # what the default budget shows of a 200-note notebook (phase 1)
GENERAL = "general"


def topic_of(line: str) -> str:
    """The pipeline named first in the line, or "general"."""
    found = [(line.find(p), p) for p in PIPELINES if p in line]
    return min(found)[1] if found else GENERAL


def split_notebook(notebook: str, keep_newest: int = KEEP_NEWEST) -> dict[str, str]:
    """Return store files: the newest notes in MEMORY.md, older ones in one file per topic."""
    lines = notebook.splitlines()
    older, newest = lines[:-keep_newest], lines[-keep_newest:]
    topics: dict[str, list[str]] = {}
    for line in older:
        topics.setdefault(topic_of(line), []).append(line)
    files = {"main/MEMORY.md": "\n".join(newest)}
    for topic in sorted(topics):
        files[f"main/{topic}.md"] = "\n".join(topics[topic])
    return files
