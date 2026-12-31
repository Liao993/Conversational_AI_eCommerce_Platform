terraform {
  required_version = ">= 1.17.3, < 2.0.0"

  # Created by bootstrap.sh. The state holds private values, so it is never in the repo.
  backend "gcs" {
    bucket = "conversational-ai-ecommerce-tfstate"
    prefix = "terraform/state"
  }

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "8.12.0"
    }
    # Only for the quota override, which exists in the beta provider alone.
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "8.12.0"
    }
  }
}

locals {
  project_id = "conversational-ai-ecommerce"
  repository = {
    id       = "1507668177"
    owner_id = "73458806"
  }
  owner = sensitive(jsondecode(data.google_storage_bucket_object_content.owner.content))
}

# The budget and quota APIs refuse a user login without a project to count the call on.
provider "google" {
  project               = local.project_id
  billing_project       = local.project_id
  user_project_override = true
}

provider "google-beta" {
  project               = local.project_id
  billing_project       = local.project_id
  user_project_override = true
}

data "google_project" "this" {}

data "google_storage_bucket_object_content" "owner" {
  bucket = "conversational-ai-ecommerce-tfstate"
  name   = "private/owner.json"
}

output "project_number" {
  value = data.google_project.this.number
}
