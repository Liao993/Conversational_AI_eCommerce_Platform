#!/usr/bin/env bash
# The first step, run once by the owner in Cloud Shell. It creates what Terraform needs
# before it can run: the project, billing, the Google services and a private bucket for
# the state. Safe to run again.
set -euo pipefail

PROJECT=conversational-ai-ecommerce
BUCKET="gs://${PROJECT}-tfstate"

read -r -p "Your Google email: " email
read -r -p "Billing account ID (like 0X0X0X-0X0X0X-0X0X0X): " billing
# Both values go into a JSON file, so anything else is refused before a change is made.
[[ $email =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]] || {
  echo "That is not an email address." >&2
  exit 1
}
[[ $billing =~ ^[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}$ ]] || {
  echo "That is not a billing account ID." >&2
  exit 1
}

if ! gcloud projects describe "$PROJECT" >/dev/null 2>&1; then
  gcloud projects create "$PROJECT" || {
    echo "Could not create the project. If the id is taken, stop and tell the agent." >&2
    exit 1
  }
fi
# The output repeats the billing account ID, so it is not printed.
gcloud billing projects link "$PROJECT" --billing-account="$billing" >/dev/null

gcloud services enable --project="$PROJECT" \
  bigquery.googleapis.com \
  billingbudgets.googleapis.com \
  cloudbilling.googleapis.com \
  cloudresourcemanager.googleapis.com \
  iam.googleapis.com \
  iamcredentials.googleapis.com \
  monitoring.googleapis.com \
  serviceusage.googleapis.com \
  storage.googleapis.com \
  sts.googleapis.com

if ! gcloud storage buckets describe "$BUCKET" >/dev/null 2>&1; then
  gcloud storage buckets create "$BUCKET" --project="$PROJECT" --location=us-east1 \
    --uniform-bucket-level-access --public-access-prevention
fi
# Old versions of the Terraform state can be brought back.
gcloud storage buckets update "$BUCKET" --versioning

# Terraform reads these two values from here, so they are never in the public repo.
printf '{"email":"%s","billing_account":"%s"}\n' "$email" "$billing" |
  gcloud storage cp - "$BUCKET/private/owner.json"

echo "Done. Next: the Terraform plan."
