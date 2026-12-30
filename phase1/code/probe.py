"""Show exactly what a pydantic-ai-harness ``Memory`` capability sends to the model.

A ``FunctionModel`` stands in for a real LLM: it records every message the agent
would send and answers "ok". Nothing leaves the machine and nothing costs money.

Run on its own to see the injection for 400 short notes:

    $PY probe.py
"""

from __future__ import annotations

import asyncio

from pydantic_ai import Agent
from pydantic_ai.messages import (
    ModelMessage,
    ModelResponse,
    RetryPromptPart,
    TextPart,
    ToolCallPart,
    ToolReturnPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai_harness import Memory
from pydantic_ai_harness.memory import InMemoryMemoryStore

# `Memory` reads "<agent_name>/MEMORY.md" from the store; the default agent_name is "main".
NOTEBOOK_PATH = "main/MEMORY.md"
# Every rendered snapshot puts the notebook under this sub-heading (see memory/_render.py).
NOTEBOOK_HEADING = "### MEMORY.md"


def part_text(part) -> str:
    """Plain text of a message part.

    Most parts hold a string. The memory snapshot part holds a list of text pieces
    (``<memory>``, the snapshot, ``</memory>``), so join them.
    """
    content = getattr(part, "content", "")
    if isinstance(content, (list, tuple)):
        return "".join(str(getattr(piece, "content", piece)) for piece in content)
    return str(content)


async def capture_first_request(notebook: str, **memory_kwargs) -> list[ModelMessage]:
    """Run one agent turn and return the messages of the first model request."""
    seen: list[list[ModelMessage]] = []

    def fake_model(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        seen.append(list(messages))
        return ModelResponse(parts=[TextPart("ok")])

    store = InMemoryMemoryStore(files={NOTEBOOK_PATH: notebook})
    agent = Agent(FunctionModel(fake_model), capabilities=[Memory(store, **memory_kwargs)])
    await agent.run("What should I know before today's triage?")
    return seen[0]


def injected_memory(notebook: str, **memory_kwargs) -> str:
    """Return the memory text the model receives for this notebook, or "" if none."""
    messages = asyncio.run(capture_first_request(notebook, **memory_kwargs))
    for message in messages:
        for part in message.parts:
            text = part_text(part)
            if NOTEBOOK_HEADING in text:
                return text
    return ""


async def _append_once(notebook: str, note: str, **memory_kwargs) -> str:
    """Have the fake model call write_memory once; return what the tool answered."""
    answers: list[str] = []

    def fake_model(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        if len(messages) == 1:  # first request: ask to append the note
            return ModelResponse(parts=[ToolCallPart("write_memory", {"content": note})])
        for part in messages[-1].parts:  # second request: the tool's answer (a return, or a retry prompt)
            if isinstance(part, (ToolReturnPart, RetryPromptPart)):
                # pydantic-ai 2.x returns a tool's ModelRetry as a ToolReturnPart with outcome="retried".
                outcome = getattr(part, "outcome", None)
                answers.append(f"{type(part).__name__}[{outcome}]: {part_text(part)}")
        return ModelResponse(parts=[TextPart("ok")])

    store = InMemoryMemoryStore(files={NOTEBOOK_PATH: notebook})
    agent = Agent(FunctionModel(fake_model), capabilities=[Memory(store, **memory_kwargs)])
    await agent.run("Save today's note.")
    return answers[0]


def append_note(notebook: str, note: str, **memory_kwargs) -> str:
    """Try to append one note with write_memory, as the agent would; return the tool's answer."""
    return asyncio.run(_append_once(notebook, note, **memory_kwargs))


def was_refused(answer: str) -> bool:
    """Whether write_memory's answer is a refusal (a retry) rather than a saved write.

    write_memory refuses by raising ModelRetry. pydantic-ai 2.x hands that back to the model as a
    ToolReturnPart whose outcome is "retried", so check the outcome, not the part type.
    """
    return answer.startswith(("ToolReturnPart[retried]", "RetryPromptPart"))


def main() -> None:
    notebook = "\n".join(f"- day {i}: note {i}" for i in range(1, 401))
    messages = asyncio.run(capture_first_request(notebook))
    for message in messages:
        for part in message.parts:
            text = part_text(part)
            print(f"--- {type(part).__name__} ({len(text)} chars)")
            if NOTEBOOK_HEADING in text:
                lines = text.splitlines()
                print("\n".join(lines[:12]))
                print(f"   ... {len(lines) - 15} more lines ...")
                print("\n".join(lines[-3:]))
            else:
                print(text[:300])


if __name__ == "__main__":
    main()
