# What a Memory agent actually sees, and finds, as its notebook grows

A small, reproducible experiment on [pydantic-ai-harness](https://pypi.org/project/pydantic-ai-harness/)
`Memory`, the capability Apache Airflow's Common AI provider uses for agent memory
(see `example_agent_memory.py` and `docs/memory.rst` in `providers/common/ai`).

`Memory` shows the agent a bounded excerpt of its notebook, the newest notes, and expects the
model to reach the rest with `read_memory` or `search_memory`. This measures how often that
happens, with defaults, on local models.

Everything is documented library behaviour. This is a measurement of what it means for an agent,
not a bug report.

## Setup

- A synthetic notebook for a daily data-platform triage agent: routine notes plus 20 planted
  durable facts, spread evenly (`phase1/code/notebook.py`). 200 notes, about 21,000 characters.
- `Memory` with default limits (`max_tokens=2000`, `max_lines=200`, 4,000-character search budget).
- 20 questions, one per fact, scored by keywords (`phase2_3/code/questions.py`); 3 repeats at
  temperature 0.3; a fresh store per run.
- Models through Ollama on a laptop: Gemma 4 E2B (Q4_K_M) and Llama 3.1 8B.
- At the default budget the model is shown the newest 66 notes: 7 of the 20 facts. The other 13
  are "dropped": only reachable through the tools.

## Results

| | Result |
|---|---|
| **Excerpt** (no model) | 200 notes → 66 shown, 7/20 facts; 600 notes → 3/20. `write_memory` refuses to append at 622 notes (64 KiB) |
| **Gemma, default Memory** | 0 lookups in 120 runs; 0% on dropped facts (same as no memory), often confidently wrong. A hint in the instructions changed nothing |
| **Gemma, question says "use search_memory"** | searched 85% of the time, right 21% (8/39). With every note in one `MEMORY.md`, all 33 searches returned the start of the file |
| **Llama 3.1 8B, default Memory** | looked up 97% of the time (almost always `read_memory`, the whole notebook), 82% right on dropped facts |
| **Fitting the budget differently** (Gemma, 200 notes) | keep newest 33%; plain summary 22% (no better); model-pinned durable facts + newest 87%, about the same as the whole notebook (85%) at a third of the tokens; perfectly pinned 98%. The model's own pins were mostly routine notes (14 of 35 real facts), and at 600 notes held 8/20 |
| **Notes split into topic files** (newest 66 stay in `MEMORY.md`) | the same 33 searches return the fact 20 times instead of 9. Asked to search, Gemma: 33% (13/39) vs 21%. Without asking: still 0 lookups |
| **Where split-layout facts were lost** (39 runs) | 13 right; 8 returned by search but not used; 14 cut because `MEMORY.md` (already shown in full) ranked first and used the 4,000-character budget; 3 no query word in the fact; 1 no search |

![search on three layouts](phase2_3/results/followups_search.png)

Charts: `phase1/results/facts_vs_size.png`, `phase2_3/results/phase2_lookups.png`,
`phase2_3/results/phase3_strategies.png`, `phase2_3/results/followups_search.png`.

## The same problem in Airflow

[`airflow_demo/`](airflow_demo/) asks one of the experiment's questions through a real `AgentOperator`, once with the default memory and once with lasting facts pinned. It includes screenshots of the run: with defaults the agent made 0 tool calls and missed a rule it had written down in October; with the facts pinned it answered correctly.

## Limits

- Two small quantised local models. Hosted models weren't tested.
- One synthetic notebook (seed 0), 20 facts. Keyword scoring is strict: it needs the planted
  reason, not only the right conclusion. All answers are in the `.jsonl` files.
- 3 repeats share a prompt, so each arm is closer to 20 questions than 60. Large effects hold
  (0/120 lookups; 0% vs 82%); close ones (87% vs 85%, 22% vs 33%) are within noise.
  `review/recompute.py` prints 95% intervals.
- One split rule (by pipeline name), and one pinning prompt.
- Phases 1–3 ran on harness 0.78.0; phase 1, the search replays and a 13-run Gemma check were
  repeated on 1.1.0 with the same results.

## Rerun

```
pip install "pydantic-ai-harness==1.1.0" "pydantic-ai-slim[openai]" matplotlib pytest
ollama pull gemma4:e2b      # then create "gemma4e2b-64k": FROM gemma4:e2b, PARAMETER num_ctx 64000

cd phase1/code   && python -m pytest -q && python measure.py && python chart.py       # no model
cd phase2_3/code && python -m pytest -q                                              # no model
python replay_searches.py && python replay_searches_split.py                         # no model
python run_phase2.py 3 && python run_phase3.py text && python run_phase3.py answers 3 # Ollama
python run_followups.py spot && python run_followups.py split                        # Ollama
python explain_split_runs.py && python analyze.py && python chart_followups.py
```

The Llama arm needs a 16k-context copy; see the docstring in `run_phase2_llama.py`.
Runs append to `results/*.jsonl` and skip what's already there.
