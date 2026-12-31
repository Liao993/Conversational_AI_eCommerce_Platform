# ADR-003: A query quota and a byte cap stop cost, the budget only warns

Status: Accepted, Dec 30, 2026 (written Dec 31, 2026)
Feature: F1 Project setup

## Context
The project must cost nothing. BigQuery gives 1 TiB of queries a month free, then charges per TiB. Billing is active, because later models need update statements.

## Decision
- A custom quota: 30 GiB of queries a day for the project, 10 GiB a day for each account.
- A byte cap on every query: 1 GB in dev and CI, 2 GB in prod. So far only the live test sets it. dbt gets it with its profile (1.3).
- A budget of 1 in the billing currency, with emails at 50, 80, 90 and 100%, counted before credits.

## Alternatives
- **Only a budget.** It sends emails and stops nothing.
- **A larger quota.** 30 GiB a day is at most 930 GiB in a month, below the free 1,024.
- **A function that switches billing off.** A real stop for everything, but more code to run, and it can remove data.
- **The Cloud Quotas API instead of the consumer override.** It is newer and in the main provider, but its examples and quota ids for these two query quotas could not be confirmed. The override needs the beta provider.

## Consequences
- Google calls the quota approximate. The byte cap limits each single query, but the caller sets it and can leave it out. The quota is the only limit that Google always enforces.
- The quota unit is MiB in the code. Sources disagreed, so the owner compares the numbers in the console before the first query (step 10).
- Storage has no hard stop. It is checked after releases.
