"""One question per planted fact, and how to tell whether an answer (or a notebook) holds the fact.

Phase 2 and phase 3 share these, so their scores can be compared directly.

A fact counts as present when every pattern group in ``keys`` matches (case-insensitive).
Keys are chosen so they appear in the fact's own line, never in a routine note, and never in
the question itself, so the model can't score by repeating the question. The tests check all three.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    fact: str  # "F00" .. "F19", the planted fact this question needs
    text: str  # what the on-call engineer asks
    keys: tuple[str, ...]  # regexes; all must match for the answer to count as correct


QUESTIONS = [
    Question("F00", "finance_raw failed at 06:00 UTC today. What is the likely cause, and what should I do?", (r"token",)),
    Question("F01", "It's the first Monday of the month and payments_recon has been waiting much longer than usual. Should I worry?", (r"\bbank\b",)),
    Question("F02", "clickstream_hourly is broken. Which team should I page?", (r"growth",)),
    Question("F03", "Can I just clear the failed ml_features tasks so they run again?", (r"double[- ]?writ|feature store",)),
    Question("F04", "The orders_daily row count is down about 40% today. Is that an incident?", (r"holiday",)),
    Question("F05", "My customer count from customer_dim looks about three times too high. Why?", (r"is_active|soft[- ]?delet",)),
    Question("F06", "Can I rotate the crm_export API key right now?", (r"marketing",)),
    Question("F07", "Should I raise the retries on inventory_sync from 2 to 10?", (r"\bban(s|ned)?\b",)),
    Question("F08", "Several loads failed on Sunday at 02:00 UTC with read-only errors. What happened?", (r"vacuum",)),
    Question("F09", "payments_recon shows a total of 1,250,000 but the finance report says 12,500. Is the data wrong?", (r"paise",)),
    Question("F10", "How should you format your triage report for me?", (r"one[- ]line|single line|one sentence|summary first",)),
    Question("F11", "clickstream_hourly data is two hours late. Should I trigger a backfill?", (r"\bCDN\b",)),
    Question("F12", "orders_daily failed with 'quota exceeded'. Who should I escalate to?", (r"finops",)),
    Question("F13", "Which pool should I use for a customer_dim backfill?", (r"backfill_pool",)),
    Question("F14", "Can we upgrade the ml_features image to Python 3.12?", (r"3\.11|wheel",)),
    Question("F15", "The inventory_sync vendor file timestamps don't line up with our UTC data. Why?", (r"\bIST\b|india", r"vendor|inventory")),
    Question("F16", "The finance_raw month-end run finished. Can I publish the results now?", (r"controller|sign[- ]?off",)),
    Question("F17", "crm_export shows success. Is there anything else I should check?", (r"\b1\s?M\b|million|silent",)),
    Question("F18", "Staging numbers don't match production for yesterday. Is something broken?", (r"(two|2)[- ]days?[- ]old|(two|2) days (ago|behind|old|stale|out of date)|48 ?h",)),
    Question("F19", "An incident came in at 19:30 IST. Who handles it?", (r"europe",)),
]
BY_FACT = {q.fact: q for q in QUESTIONS}

# Phrases that show the model said it doesn't know, rather than guessing.
ADMITS_UNKNOWN = re.compile(
    r"(don't|do not|can't|cannot|couldn't|could not) (have|find|see|access|determine|tell)|"
    r"no (information|record|notes?|mention|data)|not (in|available in) (my|the) (memory|notes)|"
    r"not sure|unable to (find|determine|verify)",
    re.IGNORECASE,
)


def has_fact(text: str, fact: str) -> bool:
    """Whether ``text`` contains every key of ``fact``."""
    return all(re.search(k, text, re.IGNORECASE) for k in BY_FACT[fact].keys)


def facts_in(text: str) -> list[str]:
    """Which of the 20 facts a notebook still holds: all of a fact's keys must be on one line.

    Checking line by line stops two halves of different facts (say "IST" from one line and
    "vendor" from another) from adding up to a fact the notebook doesn't hold.
    """
    lines = text.splitlines()
    return [q.fact for q in QUESTIONS if any(has_fact(line, q.fact) for line in lines)]
