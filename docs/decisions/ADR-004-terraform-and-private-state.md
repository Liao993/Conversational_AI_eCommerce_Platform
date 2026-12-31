# ADR-004: Terraform describes Google Cloud, and private values stay in a private bucket

Status: Accepted, Dec 30, 2026 (written Dec 31, 2026)
Feature: F1 Project setup

## Context
The setup has about 40 parts: datasets, accounts, grants, sign-in rules, limits. It must be reviewable and repeatable, and the repo is public.

## Decision
A small script (`infra/bootstrap.sh`) creates the project, links billing, turns on the services and creates a private, versioned bucket in `us-east1`. Terraform does the rest and keeps its state there. The owner's email and billing account id are typed into the script, saved in the bucket and read from it by Terraform.

## Alternatives
- **Clicks in the console.** About 30 settings, easy to get wrong and impossible to review.
- **Only `gcloud` commands.** A script that is safe to run again for every grant and limit is a poor copy of Terraform.
- **Terraform for the project itself.** It needs a state bucket, which needs a project. The script breaks that circle.
- **GitHub secrets for the two values.** The owner would type them twice, in two places.

## Consequences
- The owner runs the first apply, with rights that no agent has.
- The services are listed in the script, so a new one needs the script again.
- us-east1 is one of the regions with free storage in Cloud Storage.
