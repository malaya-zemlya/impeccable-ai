"""pytest entry point for the reduced ("quick") sweeps.

    uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/verification/exhaustive/test_exhaustive.py

Each test runs one check with the reduced instance sets and asserts that the precise statement
it tests has no violation.  The full sweeps are run with the scripts (see README.md).
"""
from __future__ import annotations

import os
import sys
from typing import Any, Callable

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import extras  # noqa: E402
import mutation_tests  # noqa: E402
import plan_a_checks  # noqa: E402
import plan_a_requests  # noqa: E402
import plan_c_checks  # noqa: E402

ALL_CHECKS: list[tuple[str, Callable[[bool], dict[str, Any]]]] = (
    plan_a_checks.CHECKS + plan_a_requests.CHECKS + plan_c_checks.CHECKS)


@pytest.fixture(scope="session")
def quick() -> bool:
    return True


@pytest.mark.parametrize("name,check", ALL_CHECKS, ids=[n.split(" ")[0] for n, _ in ALL_CHECKS])
def test_statement_holds_on_small_instances(name: str, check: Callable[[bool], dict[str, Any]],
                                            quick: bool) -> None:
    result = check(quick)
    assert result["counts"].get("VIOLATIONS", 0) == 0, (name, result["cex"])


def test_extras(tmp_path: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(extras, "HERE", str(tmp_path))       # do not overwrite results_extras.json
    assert extras.main() == 0


def test_mutations_are_detected() -> None:
    assert mutation_tests.main() == 0
