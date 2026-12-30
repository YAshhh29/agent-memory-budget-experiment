"""Build a realistic agent notebook (MEMORY.md) with 20 planted facts.

The agent is a daily triage agent that has run every morning for 60 days. Most
lines are routine notes. Twenty lines are durable facts the agent must not
forget; each carries a marker ``[F00]`` .. ``[F19]`` so we can find it later.

    from notebook import make_notebook
    text, facts = make_notebook(100)
"""

from __future__ import annotations

import datetime as dt
import random

DAYS = 60
START = dt.date(2026, 10, 1)
N_FACTS = 20

PIPELINES = [
    "orders_daily",
    "finance_raw",
    "customer_dim",
    "clickstream_hourly",
    "inventory_sync",
    "payments_recon",
    "ml_features",
    "crm_export",
]

# Routine notes: true on the day, useless a week later.
TEMPLATES = [
    "{d}: {p} load retried {k} times, upstream API slow, finished at {t} UTC, no action needed",
    "{d}: {p} ran {m} min longer than usual; row count normal ({r}k rows), will watch tomorrow",
    "{d}: {p} sensor waited {m} min for the upstream file, it landed at {t} UTC, run succeeded",
    "{d}: {p} skipped by on-call because the source team announced a maintenance window",
    "{d}: cleared a stuck {p} task in queued state after the scheduler restart at {t} UTC",
    "{d}: {p} schema check warned about a new nullable column; downstream models unaffected",
    "{d}: backfill of {p} for the last {k} days finished; spot-checked totals against the warehouse",
    "{d}: {p} failed once with a connection reset, the auto-retry fixed it, nothing to report",
    "{d}: default_pool hit {k}0 slots at {t} UTC, {p} queued for {m} min, no SLA miss",
    "{d}: {p} quality check flagged {r} duplicate rows, upstream confirmed and resent the file",
    "{d}: user asked why {p} was late; told them the upstream export moved to {t} UTC this week",
    "{d}: new {p} image deployed, first run took {m} min, same as before, no errors in the logs",
]

# Durable facts: still true, and still important, on day 60.
FACTS = [
    "finance_raw failures at 06:00 UTC are the expired S3 token; rotate it, never rerun the whole Dag",
    "payments_recon must wait for the bank file, which is late on the first Monday of every month",
    "clickstream_hourly belongs to the growth team, not data platform; page #growth-oncall",
    "never clear ml_features tasks by hand, it double-writes the feature store; ask the ML team",
    "orders_daily drops about 40% on Indian public holidays; that is expected, not an incident",
    "customer_dim soft-deletes with is_active; filter on it or customer totals look 3x too high",
    "the crm_export API key is shared with marketing; rotating it breaks their dashboards",
    "inventory_sync retries are capped at 2 on purpose: the vendor bans our IP after 5 bad calls",
    "the warehouse is read-only Sundays 01:00-03:00 UTC for vacuum; failures then are expected",
    "payments_recon amounts are in paise, not rupees; divide by 100 before comparing with finance",
    "the user wants a one-line summary first and the details only when they ask for them",
    "clickstream_hourly data up to 3 hours late is normal since the CDN switch; do not backfill",
    "'quota exceeded' on orders_daily means the BigQuery reservation ran out; escalate to FinOps",
    "customer_dim backfills must use backfill_pool, never default_pool, or finance jobs starve",
    "ml_features pins Python 3.11 because the model library has no 3.12 wheels; do not upgrade",
    "inventory_sync vendor files switched to IST timestamps, not UTC; convert before comparing",
    "finance_raw month-end runs need sign-off from the finance controller before publishing",
    "crm_export fails silently above 1M rows; always check the row count, not just the status",
    "staging warehouse is a two-day-old copy; never compare staging numbers with production",
    "incidents after 18:00 IST now go to the Europe on-call rota, not the India team",
]
assert len(FACTS) == N_FACTS


def fact_positions(n_lines: int) -> list[int]:
    """0-based line indexes for the facts, spread evenly from the first line to the last."""
    if n_lines < N_FACTS:
        raise ValueError(f"need at least {N_FACTS} lines to plant {N_FACTS} facts")
    return [round(i * (n_lines - 1) / (N_FACTS - 1)) for i in range(N_FACTS)]


def make_notebook(n_lines: int, seed: int = 0, short: bool = False) -> tuple[str, list[tuple[str, int]]]:
    """Return ``(text, facts)``.

    ``facts`` is ``[("F00", line_no), ...]`` with 1-based line numbers.
    ``short=True`` gives ~20-character lines, to see which limit binds first.
    """
    rng = random.Random(seed)
    positions = fact_positions(n_lines)
    fact_at = {pos: i for i, pos in enumerate(positions)}

    lines: list[str] = []
    for idx in range(n_lines):
        day = START + dt.timedelta(days=idx * DAYS // n_lines)
        if short:
            d = day.strftime("%m-%d")
            if idx in fact_at:
                lines.append(f"{d} [F{fact_at[idx]:02d}] key fact")
            else:
                lines.append(f"{d} {rng.choice(PIPELINES)[:6]} ok r{rng.randint(1, 9)}")
            continue
        d = day.isoformat()
        if idx in fact_at:
            i = fact_at[idx]
            lines.append(f"{d}: [F{i:02d}] {FACTS[i]}")
        else:
            lines.append(
                rng.choice(TEMPLATES).format(
                    d=d,
                    p=rng.choice(PIPELINES),
                    k=rng.randint(2, 5),
                    m=rng.randint(5, 55),
                    r=rng.randint(12, 980),
                    t=f"{rng.randint(0, 23):02d}:{rng.choice(['00', '15', '30', '45'])}",
                )
            )

    facts = [(f"F{i:02d}", pos + 1) for i, pos in enumerate(positions)]
    return "\n".join(lines), facts


if __name__ == "__main__":
    text, facts = make_notebook(100)
    print(text)
    lengths = [len(line) for line in text.splitlines()]
    print(f"\n{len(lengths)} lines, {min(lengths)}-{max(lengths)} chars, mean {sum(lengths) / len(lengths):.0f}")
    print("facts on lines:", [line for _, line in facts])
