"""The dbt profile keeps its cost caps, and the release preview lists what is new."""

import subprocess
from pathlib import Path

import pytest
import yaml

from scripts.release_preview import changes

DBT = Path(__file__).parents[1] / "dbt"
OUTPUTS = yaml.safe_load((DBT / "profiles.yml").read_text())["conversational_ecommerce"]


@pytest.mark.parametrize(
    ("target", "cap"), [("dev", 10**9), ("ci", 10**9), ("prod", 2 * 10**9)]
)
def test_every_target_has_its_byte_cap(target: str, cap: int) -> None:
    output = OUTPUTS["outputs"][target]
    assert output["maximum_bytes_billed"] == cap
    assert output["method"] == "oauth"  # the short-lived sign-in, never a key file


def test_no_target_but_dev_is_the_default() -> None:
    assert OUTPUTS["target"] == "dev"


def git(repo: Path, *args: str) -> str:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    return subprocess.run(
        ["git", "-C", str(repo), *identity, *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def merge(repo: Path, number: int, path: str) -> None:
    git(repo, "checkout", "-q", "-b", f"b{number}")
    (repo / path).parent.mkdir(exist_ok=True)
    (repo / path).write_text(str(number))
    git(repo, "add", ".")
    git(repo, "commit", "-qm", f"work {number}")
    git(repo, "checkout", "-q", "main")
    message = f"Merge pull request #{number}"
    git(repo, "merge", "-q", "--no-ff", f"b{number}", "-m", message, "-m", f"T{number}")


def test_preview_lists_only_new_merges_that_touch_dbt(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "commit", "-qm", "start", "--allow-empty")
    merge(tmp_path, 1, "dbt/a.sql")
    released = git(tmp_path, "rev-parse", "HEAD")
    merge(tmp_path, 2, "docs/b.md")
    merge(tmp_path, 3, "dbt/c.sql")

    assert changes("", tmp_path) == [
        "Merge pull request #3: T3",
        "Merge pull request #1: T1",
    ]
    assert changes(released, tmp_path) == ["Merge pull request #3: T3"]
