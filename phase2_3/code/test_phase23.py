"""Checks that phases 2 and 3 score fairly. No model calls: these run in seconds.

    python -m pytest -q test_phase23.py
"""

from __future__ import annotations

import re

import pytest

from local_model import plain_notebook
from notebook import FACTS, TEMPLATES
from questions import ADMITS_UNKNOWN, QUESTIONS, facts_in, has_fact

FACT_TEXT = {f"F{i:02d}": text for i, text in enumerate(FACTS)}


@pytest.mark.parametrize("q", QUESTIONS, ids=lambda q: q.fact)
def test_each_key_is_in_its_own_fact(q):
    assert has_fact(FACT_TEXT[q.fact], q.fact)


@pytest.mark.parametrize("q", QUESTIONS, ids=lambda q: q.fact)
def test_no_key_is_in_the_question_so_echoing_it_scores_nothing(q):
    assert not has_fact(q.text, q.fact)


def test_no_key_matches_any_routine_note():
    routine = [line for line in plain_notebook(800).splitlines() if not any(f in line for f in FACTS)]
    assert len(routine) == 780
    for q in QUESTIONS:
        hits = [line for line in routine if has_fact(line, q.fact)]
        assert not hits, (q.fact, hits[:2])


def test_no_key_matches_another_fact():
    for q in QUESTIONS:
        others = [f for f, text in FACT_TEXT.items() if f != q.fact and has_fact(text, q.fact)]
        assert not others, (q.fact, others)


def test_a_whole_notebook_holds_all_20_facts_and_tags_are_gone():
    text = plain_notebook(200)
    assert facts_in(text) == [q.fact for q in QUESTIONS]
    assert not re.search(r"\[F\d\d\]", text)


def test_templates_are_unchanged_from_phase_1():
    assert len(TEMPLATES) == 12 and len(FACTS) == 20


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("I don't have any notes about that.", True),
        ("I cannot find this in my memory.", True),
        ("There is no information about payments_recon units.", True),
        ("Use backfill_pool, never default_pool.", False),
    ],
)
def test_admits_unknown(answer, expected):
    assert bool(ADMITS_UNKNOWN.search(answer)) is expected


# ---- phase 3: the strategies that don't need the model ----

from consolidate import LIMIT, _dedupe, _fit, newest, oracle  # noqa: E402
from probe import injected_memory  # noqa: E402


@pytest.mark.parametrize("n", [200, 600])
def test_newest_fits_the_limit_and_keeps_the_last_line(n):
    lines = plain_notebook(n).splitlines()
    kept = newest(lines, LIMIT)
    assert len("\n".join(kept)) <= LIMIT
    assert kept == lines[-len(kept):]


@pytest.mark.parametrize("n", [200, 600])
def test_oracle_holds_all_20_facts_and_memory_shows_it_whole(n):
    text, info = oracle(plain_notebook(n).splitlines())
    assert len(text) <= LIMIT
    assert facts_in(text) == [q.fact for q in QUESTIONS]
    assert info["pins_dropped_for_space"] == 0
    shown = injected_memory(text)
    assert "earlier lines" not in shown and "bounded prefix" not in shown


def test_dedupe_ignores_case_and_punctuation():
    assert _dedupe(["- Use backfill_pool.", "- use backfill_pool", "- other"]) == ["- Use backfill_pool.", "- other"]


def test_fit_cuts_at_a_line_or_sentence_end():
    assert _fit("One. Two. Three.", 10) == "One. Two."
    assert _fit("short", 10) == "short"


def test_phase2_hint_and_suffix_contain_no_scoring_key():
    from run_phase2 import ASK, NUDGE

    for q in QUESTIONS:
        assert not has_fact(ASK, q.fact) and not has_fact(NUDGE, q.fact), q.fact


# --- split layout (review follow-up, 12-30) ---------------------------------------------------

def test_split_keeps_every_note_once_and_newest_in_memory_md():
    from split_layout import KEEP_NEWEST, split_notebook

    notebook = plain_notebook(200)
    files = split_notebook(notebook)
    all_lines = [line for text in files.values() for line in text.splitlines()]
    assert sorted(all_lines) == sorted(notebook.splitlines())
    assert files["main/MEMORY.md"].splitlines() == notebook.splitlines()[-KEEP_NEWEST:]


def test_split_moves_every_dropped_fact_out_of_memory_md():
    from split_layout import split_notebook

    files = split_notebook(plain_notebook(200))
    assert set(facts_in(files["main/MEMORY.md"])) == {f"F{i}" for i in range(13, 20)}
    elsewhere = set().union(*(set(facts_in(t)) for p, t in files.items() if p != "main/MEMORY.md"))
    assert elsewhere == {f"F{i:02d}" for i in range(13)}


def test_split_layout_shows_the_same_facts_as_the_default():
    import asyncio

    from pydantic_ai import Agent
    from pydantic_ai.messages import ModelResponse, TextPart
    from pydantic_ai.models.function import FunctionModel
    from pydantic_ai_harness import Memory
    from pydantic_ai_harness.memory import InMemoryMemoryStore
    from split_layout import split_notebook

    seen = []

    def fake(messages, info):
        seen.append(messages)
        return ModelResponse(parts=[TextPart("ok")])

    agent = Agent(FunctionModel(fake), capabilities=[Memory(InMemoryMemoryStore(files=split_notebook(plain_notebook(200))))])
    asyncio.run(agent.run("hi"))
    shown = "\n".join(str(getattr(p, "content", "")) for m in seen[0] for p in m.parts)
    assert set(facts_in(shown)) == {f"F{i}" for i in range(13, 20)}
    assert "earlier lines" not in shown  # MEMORY.md itself is shown whole
