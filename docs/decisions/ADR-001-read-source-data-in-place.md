# ADR-001: Read the source data in place

Status: Accepted, Dec 30, 2026
Feature: F1 Project setup

## Context
The source is the public BigQuery dataset `bigquery-public-data.thelook_ecommerce` in the US location. The project must stay inside BigQuery's free limits: 10 GiB of storage and 1 TiB of queries a month, shared by dev and prod. We found no clear licence text for the dataset.

## Decision
dbt reads the public tables directly, as sources. The project stores only what dbt builds from them. Our datasets are in the US location too, because a normal BigQuery query reads and writes in one location.

## Alternatives
- **Copy the raw tables into our project first.** This protects against changes in the source and is common when the source is a live system. Rejected: the copy uses the free storage twice (dev and prod), needs a refresh job, and stores data before the licence question is settled.
- **A small sample as seed files.** Cheap and stable, but the answers would not be about the real dataset, and the data would sit in a public repo.

## Consequences
- Google can change or remove the dataset, and our numbers would change with it. Tests on the sources have to show that.
- Views on the source read the public tables on every query, so the byte cap per query matters (ADR 003, planned in 1.2).
- The licence is settled in 2.1, before a model stores data. The first model in 1.3 is a view, so it stores none.
- We would change this if the source became unstable, or if repeated reads used up the free query limit.
