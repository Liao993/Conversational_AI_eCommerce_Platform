# The one check command, the same in threads, in CI and on a Mac: uv run just check
check:
    ruff format --check --quiet .
    ruff check --quiet .
    pytest -q

# Repair what the style check can repair by itself
fix:
    ruff check --fix --quiet .
    ruff format --quiet .
