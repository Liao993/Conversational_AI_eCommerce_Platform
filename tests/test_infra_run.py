"""The Terraform workflow runs in a public repo and applies only what the owner saw."""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location(
    "infra_run", ROOT / "scripts/infra_run.py"
)
infra_run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(infra_run)

BILLING = "0A0A0A-1B1B1B-2C2C2C"


def test_private_values_are_hidden_and_the_rest_stays() -> None:
    text = (
        f"Refreshing state... [id={BILLING}/roles/billing.viewer]\n"
        f"billingAccounts/{BILLING}/budgets/1b2c\n"
        "403 for someone.else+x@gmail.co.uk and user:owner%40example.com\n"
        "sa-dev@conversational-ai-ecommerce.iam.gserviceaccount.com"
    )
    clean = infra_run.redact(text)
    for private in (BILLING, "someone.else", "gmail", "owner%40example.com"):
        assert private not in clean
    assert "sa-dev@conversational-ai-ecommerce.iam.gserviceaccount.com" in clean
    assert "roles/billing.viewer" in clean


def change(after: str, actions: tuple = ("update",)) -> dict:
    return {
        "address": "google_bigquery_dataset.analytics",
        "change": {"actions": list(actions), "before": "1", "after": after},
    }


def test_digest_follows_the_changes_only() -> None:
    one = infra_run.digest({"resource_changes": [change("2")]})
    assert one == infra_run.digest(
        {
            "timestamp": "later",
            "resource_changes": [change("2"), change("x", ("no-op",))],
        }
    )
    assert one != infra_run.digest({"resource_changes": [change("3")]})
    assert one != infra_run.digest({"resource_changes": []})
    # A private value can't be guessed from the digest, which is public.
    assert infra_run.digest({"resource_changes": [change("a@b.com")]}) == (
        infra_run.digest({"resource_changes": [change("c@d.org")]})
    )


class FakeTerraform:
    def __init__(self, after: str, fail: str = "") -> None:
        self.after, self.fail, self.calls = after, fail, []

    def __call__(self, command: list, **_) -> subprocess.CompletedProcess:
        args = command[3:]  # bash scripts/terraform.sh -chdir=infra ...
        self.calls.append(args)
        out = f"ran {args[0]} for {BILLING}"
        if args[:2] == ["show", "-json"]:
            out = json.dumps({"resource_changes": [change(self.after)]})
        code = int(args[0] == self.fail)
        return subprocess.CompletedProcess(command, code, out, "")


@pytest.fixture
def github(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict:
    files = {name: tmp_path / name for name in ("GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY")}
    for name, path in files.items():
        monkeypatch.setenv(name, str(path))
    monkeypatch.delenv("PLAN_DIGEST", raising=False)
    return files


def run(monkeypatch, mode: str, fake: FakeTerraform) -> list:
    monkeypatch.setattr(infra_run.subprocess, "run", fake)
    infra_run.main(mode)
    return [call[0] for call in fake.calls]


def test_plan_shows_the_change_without_a_lock(github, monkeypatch, capsys) -> None:
    fake = FakeTerraform("2")
    assert "apply" not in run(monkeypatch, "plan", fake)
    assert "-lock=false" in fake.calls[1]
    summary = github["GITHUB_STEP_SUMMARY"].read_text()
    assert "ran show" in summary
    assert BILLING not in summary + capsys.readouterr().out
    assert github["GITHUB_OUTPUT"].read_text().startswith("digest=")


def test_apply_runs_the_change_that_was_shown(github, monkeypatch) -> None:
    run(monkeypatch, "plan", FakeTerraform("2"))
    monkeypatch.setenv(
        "PLAN_DIGEST", github["GITHUB_OUTPUT"].read_text().split("=")[1].strip()
    )
    fake = FakeTerraform("2")
    assert run(monkeypatch, "apply", fake)[-1] == "apply"
    assert fake.calls[-1][-1] == "tfplan"
    assert "-lock=false" not in fake.calls[1]


@pytest.mark.parametrize("seen", ["", "another"])
def test_apply_refuses_another_change(github, monkeypatch, seen: str) -> None:
    monkeypatch.setenv("PLAN_DIGEST", seen)
    fake = FakeTerraform("2")
    with pytest.raises(SystemExit, match="not the change"):
        run(monkeypatch, "apply", fake)
    assert "apply" not in [call[0] for call in fake.calls]


def test_a_failure_stops_and_stays_clean(github, monkeypatch, capsys) -> None:
    with pytest.raises(SystemExit) as stop:
        run(monkeypatch, "plan", FakeTerraform("2", fail="plan"))
    assert BILLING not in f"{stop.value}{capsys.readouterr().out}"


def test_workflow_keeps_the_click_and_the_accounts_apart() -> None:
    text = (ROOT / ".github/workflows/infra.yml").read_text()
    plan, apply = text.split("\n  apply:\n")
    assert "sa-plan@" in plan and "sa-terraform@" not in plan
    assert "environment:" not in plan
    assert "environment: infra" in apply and "sa-terraform@" in apply
    assert "needs: plan" in apply and "needs.plan.outputs.digest" in apply
    assert "pull_request" not in text
    assert "upload-artifact" not in text
