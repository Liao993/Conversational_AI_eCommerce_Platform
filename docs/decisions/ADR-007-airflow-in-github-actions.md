# ADR-007: Run Airflow inside GitHub Actions

Status: Accepted, Jan 1, 2027
Feature: F7 Airflow and operations

## Context
The weekly pipeline needs step order, retries and backfills. The budget is USD 0, with a small reserve. The owner does not want Airflow or Docker on their computer.

## Decision
Once a week GitHub Actions starts a temporary machine, runs Airflow with Cosmos on it and shuts it down. GitHub is the clock. Airflow handles order, retries and backfills.

## Alternatives
- **Google's managed Airflow.** The usual setup at work, but it costs hundreds of dollars a month.
- **Airflow in Docker on the owner's computer.** The first idea. Its only extra was showing Airflow's screen, and a recording made in a cloud session does that.
- **GitHub Actions alone.** No new tool, but no retry of a single dbt step and no backfill of a past period.

## Consequences
- No server is always on, so there is no live Airflow page to show.
- Airflow and dbt may need different package versions, so each gets its own environment. Not tested with dbt yet.
- Airflow stays only if it repeats just the failed step.
- GitHub stops schedules after 60 days without activity, so the outputs show the date of the data.
