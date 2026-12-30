"""Phase 3: four ways to fit a large notebook into the budget that Memory shows the model.

All four produce a new MEMORY.md of at most ``LIMIT`` characters, small enough that the default
``Memory`` shows all of it (checked in ``run_phase3.py``). They differ only in what they keep:

  newest   the newest notes that fit. This is what Memory already does by itself.
  summary  the local model summarises the notebook in chunks, with no hint about what matters.
  pinned   the local model lists the facts that will still be true in a month; those are
           pinned at the top, and the newest notes fill the rest of the space.
  oracle   the 20 true facts pinned, the newest notes after them: the best any pinning could do.

The model never sees the [Fnn] tags, so it has to find the facts on its own.
"""

from __future__ import annotations

import asyncio
import re

from pydantic_ai import Agent

from local_model import TEMPERATURE, make_model
from notebook import FACTS

LIMIT = 6_800  # characters; Memory's default 2,000-token budget shows about 7,100 after its guidance
CHUNK_LINES = 25
PIN_SHARE = 0.5  # pinned facts may use at most half of LIMIT; the newest notes get the rest

SUMMARY_PROMPT = (
    "Below are notes that a data-platform triage agent wrote on earlier days. "
    "Summarise them so a future run of the same agent can use them. "
    "Use at most {words} words. Reply with the summary only.\n\n{notes}"
)
PIN_PROMPT = (
    "Below are notes that a data-platform triage agent wrote on earlier days. "
    "List only the facts that will still be true and useful a month from now: rules, owners, "
    "units, schedules, and things never to do. Skip one-off events such as a single retry, delay "
    "or failure. Write one short line per fact, each starting with '- '. "
    "If there are none, reply NONE.\n\n{notes}"
)


def newest(lines: list[str], limit: int) -> list[str]:
    """The newest lines whose total length (with newlines) fits in ``limit``."""
    kept: list[str] = []
    used = 0
    for line in reversed(lines):
        if used + len(line) + 1 > limit:
            break
        kept.append(line)
        used += len(line) + 1
    return kept[::-1]


def chunks(lines: list[str], size: int = CHUNK_LINES) -> list[list[str]]:
    return [lines[i : i + size] for i in range(0, len(lines), size)]


def _fit(text: str, limit: int) -> str:
    """Cut ``text`` to ``limit`` characters at the last full line or sentence. Models overshoot limits."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind("\n"), cut.rfind(". "))
    return cut[: end + 1] if end > 0 else cut


async def _ask(agent: Agent, prompt: str) -> str:
    result = await agent.run(prompt)
    return str(result.output).strip()


def summary(lines: list[str], model=None) -> tuple[str, dict]:
    """Chunked plain summary. Each chunk gets an equal share of the budget."""
    agent = Agent(model or make_model(), model_settings={"temperature": TEMPERATURE})
    parts = chunks(lines)
    share = LIMIT // len(parts) - 2
    words = max(15, share // 7)  # roughly 7 characters per English word, spaces included

    async def run() -> list[str]:
        return [await _ask(agent, SUMMARY_PROMPT.format(words=words, notes="\n".join(p))) for p in parts]

    raw = asyncio.run(run())
    overshoot = sum(len(r) > share for r in raw)
    text = "\n\n".join(_fit(r, share) for r in raw)
    return text, {"chunks": len(parts), "share_chars": share, "chunks_cut_to_fit": overshoot}


def _dedupe(lines: list[str]) -> list[str]:
    seen, out = set(), []
    for line in lines:
        key = re.sub(r"[^a-z0-9]+", " ", line.lower()).strip()
        if key and key not in seen:
            seen.add(key)
            out.append(line)
    return out


def _with_pins(pins: list[str], lines: list[str]) -> tuple[str, int]:
    """Pinned facts first (within PIN_SHARE of the budget), then the newest notes that still fit."""
    head = "Pinned facts (still true):"
    pin_budget = int(LIMIT * PIN_SHARE)
    kept, used = [], len(head) + 1
    for pin in pins:
        if used + len(pin) + 1 > pin_budget:
            break
        kept.append(pin)
        used += len(pin) + 1
    pinned = "\n".join([head, *kept])
    tail_head = "\n\nRecent notes:\n"
    recent = newest(lines, LIMIT - len(pinned) - len(tail_head))
    return pinned + tail_head + "\n".join(recent), len(pins) - len(kept)


def pinned(lines: list[str], model=None) -> tuple[str, dict]:
    """The model lists durable facts chunk by chunk; they're pinned above the newest notes."""
    agent = Agent(model or make_model(), model_settings={"temperature": TEMPERATURE})

    async def run() -> list[str]:
        return [await _ask(agent, PIN_PROMPT.format(notes="\n".join(p))) for p in chunks(lines)]

    raw = asyncio.run(run())
    candidates = [
        "- " + line.strip().lstrip("-*• ").strip()
        for reply in raw
        for line in reply.splitlines()
        if line.strip().startswith(("-", "*", "•")) and len(line.strip()) > 3
    ]
    pins = _dedupe(candidates)
    text, dropped = _with_pins(pins, lines)
    return text, {"chunks": len(raw), "pins_proposed": len(candidates), "pins_unique": len(pins),
                  "pins_dropped_for_space": dropped}


def oracle(lines: list[str]) -> tuple[str, dict]:
    """The true facts pinned: the ceiling for any pinning strategy."""
    truth = [line for line in lines if any(f in line for f in FACTS)]
    text, dropped = _with_pins(["- " + t for t in truth], lines)
    return text, {"pins_unique": len(truth), "pins_dropped_for_space": dropped}
