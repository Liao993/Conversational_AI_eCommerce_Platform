"""The safety hook blocks the listed commands and files, and lets normal work through."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARD = Path(__file__).parents[1] / ".claude/hooks/guard.py"


def run_guard(tool: str, cwd: Path, **tool_input: str) -> int:
    call = {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd)}
    return subprocess.run(
        [sys.executable, str(GUARD)], input=json.dumps(call), text=True, check=False
    ).returncode


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", "-b", "feature", str(tmp_path)], check=True)
    return tmp_path


@pytest.mark.parametrize(
    "command",
    [
        "cat .env",
        "bq query 'DROP TABLE analytics_dev.orders'",
        "git push --force origin feature",
        "git push origin main",
        "git push origin HEAD:main",
        "dbt build --target prod",
        "dbt build --target=prod",
        "uv run dbt run -t prod --select orders",
        "dbt build --target 'prod'",
        "terraform apply",
        "terraform -chdir=infra apply tfplan",
        "terraform -chdir=infra destroy",
        "gcloud auth login",
        "gcloud auth application-default login",
        "gcloud --quiet auth login --no-launch-browser",
        "cat ~/.config/gcloud/application_default_credentials.json",
        "cp my-service-account.json /tmp/x",
        "cat gha-creds-1a2b.json",
    ],
)
def test_blocks_command(command: str, repo: Path) -> None:
    assert run_guard("Bash", repo, command=command) == 2


@pytest.mark.parametrize(
    "command",
    [
        "cat .env.example",
        "git push -u origin feature",
        "uv run just check",
        "dbt build --target dev",
        "dbt build --target ci --vars 'env: prod_like'",
        "dbt run -t dev --select product_orders",
        "terraform -chdir=infra plan -out=tfplan",
        "terraform -chdir=infra validate",
        "gcloud auth list",
        "gcloud projects list",
    ],
)
def test_allows_command(command: str, repo: Path) -> None:
    assert run_guard("Bash", repo, command=command) == 0


@pytest.mark.parametrize(
    "path",
    [
        "/repo/.env",
        "/repo/.env.local",
        "/home/me/.ssh/id_ed25519",
        "/home/me/.config/gcloud/application_default_credentials.json",
        "/home/me/.config/gcloud/credentials.db",
        "/repo/my-service-account.json",
        "/repo/gha-creds-1a2b.json",
    ],
)
def test_blocks_file(path: str, repo: Path) -> None:
    assert run_guard("Read", repo, file_path=path) == 2


@pytest.mark.parametrize(
    "path", ["/repo/.env.example", "/repo/dbt/models/orders.sql", "/repo/package.json"]
)
def test_allows_file(path: str, repo: Path) -> None:
    assert run_guard("Read", repo, file_path=path) == 0


def test_blocks_plain_push_on_main(repo: Path) -> None:
    subprocess.run(["git", "-C", str(repo), "branch", "-m", "main"], check=True)
    assert run_guard("Bash", repo, command="git push") == 2
