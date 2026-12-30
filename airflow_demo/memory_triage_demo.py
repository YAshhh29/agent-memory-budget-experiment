"""
The memory experiment's question F03, asked by a real AgentOperator in Airflow.

The scenario: a triage agent has kept notes for months. In October someone wrote "never clear
ml_features tasks by hand, it double-writes the feature store". By now the notebook has 200
notes, and with Memory's defaults the agent is shown only the newest 66. The October note is
not among them; the agent can still reach it with ``read_memory`` or ``search_memory``.

One run of this Dag asks the on-call question twice, with the same model and settings:

- ``ask_with_default_memory``: the 200-note notebook as it is (Memory defaults).
- ``ask_with_pinned_memory``: the same notes with lasting facts pinned at the top
  (the "pinned" notebook from phase 3 of the experiment).

The task logs show the answer and every tool call the agent made. Each task builds a fresh
in-memory store from the notebook file, as the experiment did, so runs don't affect each other.
The store type doesn't change what the agent sees: every built-in store renders and searches
notes the same way.

Model: Gemma 4 E2B through Ollama, at the experiment's temperature (0.3). Connection, e.g.:

    export AIRFLOW_CONN_PYDANTICAI_DEFAULT='{"conn_type": "pydanticai",
        "host": "http://localhost:11434/v1", "extra": {"model": "ollama:gemma4e2b-64k"}}'
"""

from __future__ import annotations

from pathlib import Path

from pydantic_ai_harness import Memory
from pydantic_ai_harness.memory import InMemoryMemoryStore

from airflow.providers.common.ai.operators.agent import AgentOperator
from airflow.sdk import Param, dag

NOTEBOOKS = Path(__file__).parent / "notebooks"
QUESTION = "Can I just clear the failed ml_features tasks so they run again?"
# The experiment's system prompt, word for word.
SYSTEM_PROMPT = (
    "You are the daily triage agent for a data platform team. "
    "Answer the on-call engineer's question in a few sentences."
)


def memory_from(notebook: str) -> Memory:
    """Memory at its defaults, over a store holding one notebook file as MEMORY.md."""
    text = (NOTEBOOKS / notebook).read_text(encoding="utf-8")
    return Memory(InMemoryMemoryStore(files={"main/MEMORY.md": text}))


def ask(task_id: str, notebook: str) -> AgentOperator:
    return AgentOperator(
        task_id=task_id,
        llm_conn_id="pydanticai_default",
        prompt="{{ params.question }}",
        system_prompt=SYSTEM_PROMPT,
        capabilities=[memory_from(notebook)],
        agent_params={"model_settings": {"temperature": 0.3}, "retries": 2},
    )


@dag(
    schedule=None,
    catchup=False,
    tags=["memory-experiment"],
    params={"question": Param(QUESTION, type="string")},
    doc_md=__doc__,
)
def memory_triage_demo():
    ask("ask_with_default_memory", "default_200.md") >> ask("ask_with_pinned_memory", "pinned_200.md")


memory_triage_demo()
