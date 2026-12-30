"""Checks that the experiment measures what it claims to measure.

    $PY -m pytest -q test_memexp.py
"""

from __future__ import annotations

import pytest

from measure import MAX_MEMORY_SIZE, TODAYS_NOTE, measure_one, notebook_lines_in
from notebook import N_FACTS, fact_positions, make_notebook
from probe import append_note, injected_memory, was_refused


@pytest.mark.parametrize("n", [20, 50, 800])
def test_facts_are_spread_from_first_line_to_last(n):
    positions = fact_positions(n)
    assert positions[0] == 0
    assert positions[-1] == n - 1
    assert len(set(positions)) == N_FACTS


def test_same_seed_gives_same_notebook_and_different_seed_does_not():
    assert make_notebook(200, seed=3) == make_notebook(200, seed=3)
    assert make_notebook(200, seed=3)[0] != make_notebook(200, seed=4)[0]


@pytest.mark.parametrize("short", [False, True])
def test_every_marker_appears_once_on_its_recorded_line(short):
    text, facts = make_notebook(400, short=short)
    lines = text.splitlines()
    assert len(lines) == 400
    for marker, line_no in facts:
        assert text.count(f"[{marker}]") == 1
        assert f"[{marker}]" in lines[line_no - 1]


def test_realistic_lines_are_realistic_length_and_short_lines_are_short():
    realistic = [len(x) for x in make_notebook(400)[0].splitlines()]
    short = [len(x) for x in make_notebook(400, short=True)[0].splitlines()]
    assert 60 <= min(realistic) and max(realistic) <= 160
    assert max(short) <= 25


def test_a_small_notebook_is_injected_whole():
    text, _ = make_notebook(20)
    shown, dropped, truncated = notebook_lines_in(injected_memory(text))
    assert shown == text.splitlines()
    assert dropped == 0
    assert not truncated


def test_a_large_notebook_keeps_the_newest_lines_and_says_how_many_it_dropped():
    text, _ = make_notebook(400)
    injection = injected_memory(text)
    shown, dropped, truncated = notebook_lines_in(injection)
    assert not truncated
    assert shown == text.splitlines()[-len(shown) :]
    assert dropped == 400 - len(shown) > 0
    assert 'read_memory("MEMORY.md")' in injection


def test_short_lines_hit_max_lines_before_max_tokens():
    row = measure_one("short", 400, 2_000)
    assert row.binding == "max_lines"
    assert row.lines_in == 200


def test_realistic_lines_hit_max_tokens_before_max_lines():
    row = measure_one("realistic", 400, 2_000)
    assert row.binding == "max_tokens"
    assert row.lines_in < 200


def test_injection_never_exceeds_the_token_budget():
    # Memory estimates 4 characters per token; the whole snapshot must fit in max_tokens.
    for n in (400, 800):
        for budget in (2_000, 4_000, 8_000):
            row = measure_one("realistic", n, budget)
            assert row.chars <= budget * 4


def test_a_notebook_over_max_memory_size_hides_the_newest_notes():
    text, _ = make_notebook(800)
    assert len(text) > MAX_MEMORY_SIZE
    row = measure_one("realistic", 800, 2_000)
    assert row.file_truncated
    assert row.newest_line_in < 800  # the newest notes, including today's, are not shown
    assert "F19" not in row.facts_seen.split()  # the newest planted fact is lost


def test_write_memory_refuses_to_grow_the_notebook_past_max_memory_size():
    small, _ = make_notebook(100)
    assert not was_refused(append_note(small, TODAYS_NOTE))
    # Just under the limit: today's note would push it over, so the write is refused.
    nearly_full = make_notebook(622)[0]  # 65,488 chars; measure.py finds 622 as the first refused size
    assert len(nearly_full) <= MAX_MEMORY_SIZE < len(nearly_full) + len(TODAYS_NOTE) + 1
    assert "the limit is 65536" in append_note(nearly_full, TODAYS_NOTE)
    # Already over the limit (written outside the agent): no write can be made at all.
    over, _ = make_notebook(700)
    assert "cannot be changed from partial content" in append_note(over, TODAYS_NOTE)
