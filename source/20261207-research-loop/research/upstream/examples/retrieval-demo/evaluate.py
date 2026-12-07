#!/usr/bin/env python3
"""Evaluate two string lookups on a hand-built fixture; no network or dependencies."""

import json
from pathlib import Path


def exact_lookup(query, corpus):
    """Return the matching corpus string, or None if no string is identical."""
    return next((item for item in corpus if item == query), None)


def normalized_lookup(query, corpus):
    """Match after strip+casefold; return the original corpus string."""
    normalized_query = query.strip().casefold()
    return next(
        (item for item in corpus if item.strip().casefold() == normalized_query),
        None,
    )


def evaluate(fixture):
    """Produce deterministic query-level observations and correct-query counts."""
    methods = {
        "exact_string_lookup": exact_lookup,
        "strip_casefold_lookup": normalized_lookup,
    }
    rows = []
    correct_counts = {name: 0 for name in methods}
    for case in fixture["queries"]:
        observations = {}
        for name, lookup in methods.items():
            returned = lookup(case["query"], fixture["corpus"])
            correct = returned == case["expected"]
            observations[name] = {"returned": returned, "correct": correct}
            correct_counts[name] += int(correct)
        rows.append(
            {
                "query": case["query"],
                "expected": case["expected"],
                "observations": observations,
            }
        )
    return {
        "fixture_id": fixture["fixture_id"],
        "record_date": fixture["created_at"],
        "data_kind": fixture["data_kind"],
        "outcome": "correct query count",
        "query_count": len(rows),
        "correct_counts": correct_counts,
        "observed_difference_correct_queries": (
            correct_counts["strip_casefold_lookup"]
            - correct_counts["exact_string_lookup"]
        ),
        "query_results": rows,
        "scope": fixture["evaluation"]["generalization"],
    }


def main():
    directory = Path(__file__).resolve().parent
    fixture = json.loads((directory / "fixture.json").read_text(encoding="utf-8"))
    results = evaluate(fixture)
    serialized = json.dumps(results, indent=2, ensure_ascii=False) + "\n"
    (directory / "results.json").write_text(serialized, encoding="utf-8")
    print(serialized, end="")


if __name__ == "__main__":
    main()
