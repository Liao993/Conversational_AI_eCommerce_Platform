# The one check command, the same in threads, in CI and on a Mac: uv run just check
check:
    ruff format --check --quiet .
    ruff check --quiet .
    pytest -q
    sqlfluff lint dbt/models dbt/macros
    dbt parse --quiet --no-partial-parse --project-dir dbt --profiles-dir dbt
    # dbt 2.0 reads the project too. It only warns: we are on 1.12 until metrics work with 2.0.
    dbt parse --use-v2-parser --quiet --no-partial-parse --project-dir dbt --profiles-dir dbt || echo "WARNING: the dbt 2.0 parser can't read the project"
    bash scripts/terraform.sh -chdir=infra fmt -check -recursive
    bash scripts/terraform.sh -chdir=infra init -backend=false -input=false > /dev/null
    bash scripts/terraform.sh -chdir=infra validate
    bash scripts/terraform.sh -chdir=infra test

# Repair what the style check can repair by itself
fix:
    ruff check --fix --quiet .
    ruff format --quiet .
    sqlfluff fix dbt/models dbt/macros
    bash scripts/terraform.sh -chdir=infra fmt -recursive
