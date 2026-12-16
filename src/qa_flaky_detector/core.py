"""Flakiness scoring from repeated test runs (outcomes + timing + order)."""

from __future__ import annotations

import random
import statistics
import time
from collections import defaultdict


def analyse_runs(records):
    by_test = defaultdict(list)
    for record in records or []:
        by_test[str(record.get("test", ""))].append(record)
    results = {}
    for name, runs in sorted(by_test.items()):
        outcomes = [str(r.get("outcome", "")).lower() for r in runs]
        passes = outcomes.count("passed")
        failures = len(outcomes) - passes
        flips = sum(1 for a, b in zip(outcomes, outcomes[1:], strict=False) if a != b)
        durations = [float(r.get("duration", 0) or 0) for r in runs]
        mean = statistics.fmean(durations) if durations else 0.0
        stdev = statistics.pstdev(durations) if len(durations) > 1 else 0.0
        flake_rate = 2 * min(passes, failures) / len(outcomes) if outcomes else 0.0
        results[name] = {
            "runs": len(runs),
            "passes": passes,
            "failures": failures,
            "flips": flips,
            "flake_rate": round(flake_rate, 6),
            "is_flaky": failures > 0 and passes > 0,
            "mean_duration": round(mean, 6),
            "duration_cv": round(stdev / mean, 6) if mean else 0.0,
        }
    flaky = [name for name, r in results.items() if r["is_flaky"]]
    return {
        "tests": results,
        "flaky_tests": flaky,
        "total_runs": sum(r["runs"] for r in results.values()),
        "flake_score": round(
            sum(r["flake_rate"] for r in results.values()) / max(1, len(results)), 6
        ),
    }


def run_suite(suite, repeats=5, seed=42, shuffle=False):
    rng = random.Random(seed)
    records = []
    names = sorted(suite)
    for run in range(int(repeats)):
        order = list(names)
        if shuffle:
            rng.shuffle(order)
        for name in order:
            start = time.monotonic()
            try:
                suite[name]()
                outcome = "passed"
            except Exception:
                outcome = "failed"
            records.append(
                {"test": name, "outcome": outcome, "duration": time.monotonic() - start, "run": run}
            )
    return analyse_runs(records)
