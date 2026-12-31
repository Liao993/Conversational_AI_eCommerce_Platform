"""The live test of step 11 must not pass by accident, and never query without a cap."""

import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "dev_checks", Path(__file__).parents[1] / "scripts/dev_checks.py"
)
dev_checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dev_checks)


def test_cost_of_one_run_and_of_a_daily_job() -> None:
    one, month = dev_checks.cost_usd(3 * 2**40)
    assert one == pytest.approx(2 * 6.25)  # the first TiB of a month is free
    assert month == pytest.approx((3 * 30 - 1) * 6.25)
    assert dev_checks.cost_usd(2**30) == (0, 0)


@pytest.mark.parametrize(
    ("code", "output", "ok"),
    [
        (1, "Access Denied: Dataset analytics_prod", True),
        (1, "BigQuery error: Access\nDenied: Dataset", True),  # bq wraps lines
        (0, "Created", False),  # it must fail
        (1, "Network unreachable", False),  # and for the right reason
    ],
)
def test_refusal_needs_the_expected_reason(code: int, output: str, ok: bool) -> None:
    if ok:
        dev_checks.expect_refused("write to prod", code, output, "Access Denied")
    else:
        with pytest.raises(SystemExit):
            dev_checks.expect_refused("write to prod", code, output, "Access Denied")


def test_every_query_that_runs_has_a_byte_cap(monkeypatch) -> None:
    commands = []

    def fake_run(args, **_):
        commands.append(args)
        return dev_checks.subprocess.CompletedProcess(args, 0, "{}", "")

    monkeypatch.setattr(dev_checks.subprocess, "run", fake_run)
    dev_checks.bq_query("SELECT 1")
    dev_checks.bq_query("SELECT 1", cap=10_485_760)
    dev_checks.bq_query("SELECT 1", dry_run=True)
    assert "--maximum_bytes_billed=1000000000" in commands[0]
    assert "--maximum_bytes_billed=10485760" in commands[1]
    assert "--dry_run" in commands[2]
