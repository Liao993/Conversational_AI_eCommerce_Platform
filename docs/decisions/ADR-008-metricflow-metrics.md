# ADR-008: Define metrics once, in MetricFlow

Status: Accepted, Jan 1, 2027
Feature: F8 Metrics

## Context
An AI that writes its own SQL can return a number that looks right and is wrong. The AI and the dashboard must mean the same by "revenue".

## Decision
Metrics are MetricFlow definitions on the gold tables. One function asks MetricFlow, and Ask, Report and our own MCP server call it. The dashboard reads the gold tables directly, and a test compares the two.

## Alternatives
- **The AI writes SQL for every question.** It covers more questions, but each answer can define a metric differently. It stays only for questions outside the metrics, behind a SQL guard.
- **Metrics as dbt models.** Simpler, but every new grouping needs a new model. This is the fallback.
- **dbt's paid semantic layer, or ready-made MCP servers.** Paid, or built to help developers and run free SQL.

## Consequences
- dbt stays on 1.12, because MetricFlow did not yet support a newer dbt when checked on Jan 1, 2027. Check again before F8.
- Nothing here is tested yet. F8 is the first trial.
