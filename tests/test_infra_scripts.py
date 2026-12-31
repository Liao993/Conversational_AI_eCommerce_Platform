"""The start script refuses bad input before it changes anything in Google Cloud."""

import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
BILLING = "0A0A0A-1B1B1B-2C2C2C"


def bootstrap(tmp_path: Path, typed: str) -> tuple[int, str]:
    """Run bootstrap.sh with a gcloud that only writes down what it was asked."""
    log = tmp_path / "gcloud.log"
    fake = tmp_path / "gcloud"
    fake.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n')
    fake.chmod(0o755)
    env = os.environ | {"PATH": f"{tmp_path}:{os.environ['PATH']}"}
    result = subprocess.run(
        ["bash", str(ROOT / "infra/bootstrap.sh")],
        input=typed,
        text=True,
        capture_output=True,
        env=env,
        check=False,
    )
    return result.returncode, log.read_text() if log.exists() else ""


@pytest.mark.parametrize(
    "typed",
    [
        f"not-an-email\n{BILLING}\n",
        "owner@example.com\n12345\n",
        f'a"b@example.com\n{BILLING}\n',
        "",
    ],
)
def test_bad_input_changes_nothing(tmp_path: Path, typed: str) -> None:
    code, calls = bootstrap(tmp_path, typed)
    assert code != 0
    assert calls == ""


def test_good_input_links_billing_and_saves_the_values(tmp_path: Path) -> None:
    code, calls = bootstrap(tmp_path, f"owner@example.com\n{BILLING}\n")
    assert code == 0
    assert (
        f"billing projects link conversational-ai-ecommerce --billing-account={BILLING}"
        in calls
    )
    assert "gs://conversational-ai-ecommerce-tfstate/private/owner.json" in calls
