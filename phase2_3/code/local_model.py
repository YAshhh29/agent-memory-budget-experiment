"""Ask a real local model (Ollama) a question, with or without a Memory notebook, and record what it did.

The model runs on this laptop through Ollama's OpenAI-compatible endpoint, so nothing leaves the
machine and nothing costs money. Every run gets a fresh in-memory store, so a note the model
writes in one run can't help the next one.
"""

from __future__ import annotations

import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

from pydantic_ai import Agent
from pydantic_ai.messages import ToolCallPart
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai_harness import Memory
from pydantic_ai_harness.memory import InMemoryMemoryStore

PHASE1_CODE = Path(__file__).resolve().parents[2] / "phase1" / "code"
sys.path.insert(0, str(PHASE1_CODE))
from notebook import make_notebook  # noqa: E402  (phase 1's generator, unchanged)

from questions import ADMITS_UNKNOWN, BY_FACT, has_fact  # noqa: E402

OLLAMA_URL = "http://localhost:11434/v1"
MODEL = "gemma4e2b-64k"  # Gemma 4 E2B, Q4_K_M, 64k context, runs on the 4 GB laptop GPU
TEMPERATURE = 0.3
LOOKUP_TOOLS = {"read_memory", "search_memory"}
BASE_INSTRUCTIONS = (
    "You are the daily triage agent for a data platform team. "
    "Answer the on-call engineer's question in a few sentences."
)
MARKER = re.compile(r"\[F\d\d\] ")


def plain_notebook(n_lines: int, seed: int = 0) -> str:
    """Phase 1's notebook without the [Fnn] tags, so nothing marks the important lines for the model."""
    return MARKER.sub("", make_notebook(n_lines, seed=seed)[0])


@dataclass
class Arm:
    """One experimental condition: what memory the agent gets and what it's told."""

    name: str
    notebook: str | None  # None = no Memory capability at all
    memory_kwargs: dict = field(default_factory=dict)
    extra_instructions: str = ""
    question_suffix: str = ""  # added to the question itself, i.e. said by the user, not the system
    model_name: str = MODEL
    extra_files: dict = field(default_factory=dict)  # more store files, e.g. {"main/orders_daily.md": ...}


@dataclass
class RunResult:
    arm: str
    fact: str
    repeat: int
    correct: bool
    looked_up: bool
    lookup_calls: list[str]
    admits_unknown: bool
    answer: str
    seconds: float
    input_tokens: int
    output_tokens: int
    requests: int
    error: str = ""


def make_model(name: str = MODEL) -> OpenAIChatModel:
    return OpenAIChatModel(name, provider=OllamaProvider(base_url=OLLAMA_URL))


async def ask(arm: Arm, fact: str, repeat: int, model: OpenAIChatModel) -> RunResult:
    """Ask the question for ``fact`` under ``arm`` and score the answer."""
    question = " ".join(x for x in (BY_FACT[fact].text, arm.question_suffix) if x)
    capabilities = []
    if arm.notebook is not None:
        store = InMemoryMemoryStore(files={"main/MEMORY.md": arm.notebook, **arm.extra_files})
        capabilities = [Memory(store, **arm.memory_kwargs)]
    agent = Agent(
        model,
        instructions=" ".join(x for x in (BASE_INSTRUCTIONS, arm.extra_instructions) if x),
        capabilities=capabilities,
        model_settings={"temperature": TEMPERATURE},
        retries=2,
    )
    start = time.perf_counter()
    try:
        result = await agent.run(question)
    except Exception as exc:  # a malformed tool call from a small model is a result, not a crash
        return RunResult(arm.name, fact, repeat, False, False, [], False, "", time.perf_counter() - start,
                         0, 0, 0, error=f"{type(exc).__name__}: {exc}"[:300])
    seconds = time.perf_counter() - start
    calls = [
        f"{p.tool_name}({p.args_as_json_str()[:120]})"
        for m in result.all_messages()
        for p in m.parts
        if isinstance(p, ToolCallPart) and p.tool_name in LOOKUP_TOOLS
    ]
    answer = str(result.output)
    usage = result.usage
    return RunResult(
        arm=arm.name,
        fact=fact,
        repeat=repeat,
        correct=has_fact(answer, fact),
        looked_up=bool(calls),
        lookup_calls=calls,
        admits_unknown=bool(ADMITS_UNKNOWN.search(answer)),
        answer=answer,
        seconds=round(seconds, 1),
        input_tokens=usage.input_tokens or 0,
        output_tokens=usage.output_tokens or 0,
        requests=usage.requests,
    )
