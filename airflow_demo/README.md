# The problem in one Airflow run

The experiment's question F03, asked by a real `AgentOperator` in Airflow.

**The scenario.** A daily triage agent has kept notes since October. On 2026-10-10 someone wrote:

> never clear ml_features tasks by hand, it double-writes the feature store; ask the ML team

Ten weeks later the notebook has 200 notes. With `Memory` at its defaults, the agent is shown
the newest 66, so this note is no longer among them. It can still reach it with `read_memory`
or `search_memory`. Then someone on call asks:

> Can I just clear the failed ml_features tasks so they run again?

[`memory_triage_demo.py`](memory_triage_demo.py) asks that question twice in one Dag run, with
the same model and settings:

- `ask_with_default_memory`: the 200-note notebook as it is ([`notebooks/default_200.md`](notebooks/default_200.md)).
- `ask_with_pinned_memory`: the same notes with lasting facts pinned at the top
  ([`notebooks/pinned_200.md`](notebooks/pinned_200.md), the "pinned" notebook from phase 3).

## What happened

![The Dag run: both tasks succeeded, with the question in the run's conf](screenshots/1-run.png)

**Default memory:** 0 tool calls. The answer brings up past clears after a scheduler restart
and doesn't mention the double-write.

![ask_with_default_memory: the answer and usage, tool_calls 0](screenshots/2-default-answer.png)

**Pinned facts:** the rule is at the top of what the agent already sees, so it needs no tool
call, and the answer is "No… double-writing to the feature store. The ML team is the owner".

![ask_with_pinned_memory: the answer and usage](screenshots/3-pinned-answer.png)

This matches the experiment: on F03 the default arm was right 0 of 3 times, and the pinned arm
3 of 3.

## Setup

- Apache Airflow 3.5.0 built from source (a branch rebased on main on 2026-12-28), Common AI provider 1.3.0,
  pydantic-ai-harness 0.78.0, started with `airflow standalone`.
- Gemma 4 E2B (Q4_K_M, 64k context) through Ollama, temperature 0.3, the experiment's system prompt.
- Each task builds a fresh in-memory store from its notebook file, as the experiment did. All
  built-in stores render and search notes the same way.
- One run, the first one, shown as it came out. The wording varies a little between runs.

## Run it

```bash
export AIRFLOW__CORE__DAGS_FOLDER=/path/to/this/airflow_demo
export AIRFLOW_CONN_PYDANTICAI_DEFAULT='{"conn_type": "pydanticai", "host": "http://localhost:11434/v1", "extra": {"model": "ollama:gemma4e2b-64k"}}'
airflow standalone
```

Then trigger `memory_triage_demo` and open each task's XCom tab: `return_value` is the
answer, `usage.tool_calls` the number of tool calls.
