# The one check command, the same in threads, in CI and on a Mac: uv run just check
check:
    ruff format --check --quiet .
    ruff check --quiet .
    pytest -q
    bash scripts/terraform.sh -chdir=infra fmt -check -recursive
    bash scripts/terraform.sh -chdir=infra init -backend=false -input=false > /dev/null
    bash scripts/terraform.sh -chdir=infra validate
    bash scripts/terraform.sh -chdir=infra test

# Repair what the style check can repair by itself
fix:
    ruff check --fix --quiet .
    ruff format --quiet .
    bash scripts/terraform.sh -chdir=infra fmt -recursive
