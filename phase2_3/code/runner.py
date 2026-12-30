"""Run every (arm, question, repeat) once, appending one JSON line per run. Safe to stop and restart."""

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict
from pathlib import Path

from local_model import Arm, ask, make_model

RESULTS = Path(__file__).resolve().parent.parent / "results"


def done_keys(path: Path) -> set[tuple[str, str, int]]:
    """Runs already recorded, so a restart picks up where it stopped (errored runs are retried)."""
    if not path.exists():
        return set()
    keys = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if not row["error"]:
            keys.add((row["arm"], row["fact"], row["repeat"]))
    return keys


def run_all(arms: list[Arm], facts: list[str], repeats: int, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    done = done_keys(out)
    models = {name: make_model(name) for name in {a.model_name for a in arms}}
    todo = [(a, f, r) for r in range(repeats) for a in arms for f in facts if (a.name, f, r) not in done]
    print(f"{out.name}: {len(done)} done, {len(todo)} to run", flush=True)

    async def main() -> None:
        for i, (arm, fact, repeat) in enumerate(todo, 1):
            result = await ask(arm, fact, repeat, models[arm.model_name])
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(result), ensure_ascii=False) + "\n")
            flag = "ERR" if result.error else ("ok " if result.correct else "-- ")
            print(f"[{i}/{len(todo)}] {flag} {arm.name:16} {fact} r{repeat} {result.seconds:5.1f}s "
                  f"lookups={len(result.lookup_calls)}", flush=True)

    asyncio.run(main())
