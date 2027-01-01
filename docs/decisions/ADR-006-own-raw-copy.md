# ADR-006: Keep our own raw copy of the source

Status: Accepted, Jan 1, 2027. Replaces [ADR-001](ADR-001-read-source-data-in-place.md) once F2 has built the raw layer.
Feature: F2 Raw data

## Context
ADR-001 read `thelook_ecommerce` in place to save free storage. The confirmed project plan now needs customer history and 50 fixed test questions. Both stop matching if Google changes the public data. It also needs files that arrive over time, so that incremental loading has something real to do.

## Decision
- Copy the public tables once into our own raw dataset, through Cloud Storage. Dev and prod share that one copy.
- Add a small daily file of changed customers and orders. We generate it, and the docs say so.
- Add two public sources, joined by country through a dbt seed: daily exchange rates from the European Central Bank (order date and currency) and population and income per country from the World Bank (country code and year).

## Alternatives
- **Keep reading in place.** No extra storage, but numbers and test answers can change without notice.
- **Generated advertising spend as the second source.** Rejected: we would have invented the numbers.
- **US Census figures by state.** Rejected: published analyses put US customers at about 22%.
- **Another shop dataset.** Google's Analytics sample holds only web data. Olist has real orders but, as far as we know, no clicks or stock.

## Consequences
- We use more of the free 10 GiB of storage.
- The licence of the shop data is still unclear. F2 settles it before anything is copied.
- The ECB file has no Colombian peso, so those orders stay in US dollars.
- Both outside sources must be named in the README, and converted amounts are our own calculation.
