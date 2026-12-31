# Conversational AI for E-commerce

Business users ask questions about an online shop in plain English and get correct, explainable answers from tested BigQuery tables.

**Status:** project setup. See [implementation status](docs/implementation-status.md).

## Stack

| Part | Tool |
| --- | --- |
| Data | BigQuery, public dataset `thelook_ecommerce`, read in place |
| Transformation | dbt |
| Cloud setup | Terraform |
| Checks and releases | GitHub Actions, without a Google key file |
| Python environment | uv |

## Run the checks

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
uv run just check
```

## Docs

- [Architecture](docs/architecture.md)
- [Implementation status](docs/implementation-status.md)
- [Decision records](docs/decisions/)
- [Build notes of epic 1](docs/epics/epic-1.md)

The rules for AI agents that work in this repo are in [AGENTS.md](AGENTS.md).
