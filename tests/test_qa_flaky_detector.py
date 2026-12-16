import json

from qa_flaky_detector import analyse_runs, run_suite
from qa_flaky_detector.cli import main

RECORDS = [
    {"test": "a", "outcome": "passed", "duration": 0.1},
    {"test": "a", "outcome": "failed", "duration": 0.2},
    {"test": "a", "outcome": "passed", "duration": 0.15},
    {"test": "b", "outcome": "passed", "duration": 0.1},
    {"test": "b", "outcome": "passed", "duration": 0.1},
]


def test_flake_scoring():
    report = analyse_runs(RECORDS)
    assert report["flaky_tests"] == ["a"]
    assert report["tests"]["a"]["flake_rate"] == round(2 / 3, 6)
    assert report["tests"]["b"]["is_flaky"] is False


def test_run_suite():
    calls = {"n": 0}

    def sometimes():
        calls["n"] += 1
        if calls["n"] % 2:
            raise AssertionError("odd runs fail")

    report = run_suite({"sometimes": sometimes, "stable": lambda: True}, repeats=4)
    assert report["tests"]["sometimes"]["is_flaky"] is True


def test_cli(capsys):
    assert main(["--demo", "--repeats", "4", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert "stable-test" in payload["tests"]
