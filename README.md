# qa-flaky-detector

Runs suites repeatedly to score flakiness rates, flip counts, timing variance (CV), and order-shuffle sensitivity. Built with Python for property testing, fuzzing, and load simulation, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Flaky tests erode CI trust. This detector quantifies flake rate (2·min(pass,fail)/n), outcome flips, and duration variance from run records or live suites.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Analyse recorded runs:

```bash
qa-flaky-detector runs.jsonl --json
```

3. Run the demo suite:

```bash
qa-flaky-detector --demo --repeats 10 --json
```

## Architecture

`analyse_runs` aggregates per-test outcomes/durations; `run_suite` executes callables repeatedly (optionally shuffled order per run) timing each with `monotonic`. Flake score averages per-test flake rates.

## Usage

```python
from qa_flaky_detector import analyse_runs

report = analyse_runs(records)
print(report["flaky_tests"])
```

CLI flags: positional `records` (or `-`), `--demo`, `--repeats`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
