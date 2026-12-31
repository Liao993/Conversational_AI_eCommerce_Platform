# Plans the whole setup against fake providers: no Google login and nothing is created.

mock_provider "google" {
  mock_data "google_storage_bucket_object_content" {
    defaults = {
      content = "{\"email\":\"owner@example.com\",\"billing_account\":\"0A0A0A-1B1B1B-2C2C2C\"}"
    }
  }
  mock_data "google_project" {
    defaults = {
      number = "123456789012"
    }
  }
}

mock_provider "google-beta" {}

run "cost_controls" {
  command = plan

  assert {
    condition     = google_service_usage_consumer_quota_override.query_per_day["project"].override_value == "30720"
    error_message = "The project quota must be 30 GiB a day, in MiB."
  }
  assert {
    condition     = google_service_usage_consumer_quota_override.query_per_day["user"].override_value == "10240"
    error_message = "The quota per account must be 10 GiB a day, in MiB."
  }
  assert {
    condition     = google_billing_budget.monthly.amount[0].specified_amount[0].units == "1"
    error_message = "The budget must be 1 in the billing currency."
  }
  assert {
    condition     = toset([for rule in google_billing_budget.monthly.threshold_rules : rule.threshold_percent]) == toset([0.5, 0.8, 0.9, 1])
    error_message = "Alerts must be at 50, 80, 90 and 100%."
  }
  assert {
    condition     = google_billing_budget.monthly.budget_filter[0].credit_types_treatment == "EXCLUDE_ALL_CREDITS"
    error_message = "Credits must not hide cost from the alerts."
  }
}

run "datasets" {
  command = plan

  assert {
    condition     = google_bigquery_dataset.analytics["analytics_dev"].default_table_expiration_ms == 365 * 24 * 60 * 60 * 1000
    error_message = "Dev tables expire after 365 days."
  }
  assert {
    condition     = google_bigquery_dataset.analytics["analytics_prod"].default_table_expiration_ms == null
    error_message = "Prod tables never expire."
  }
}

run "accounts" {
  command = plan

  assert {
    condition     = toset(keys(google_service_account.sa)) == toset(["sa-dev", "sa-ci-pr", "sa-prod", "sa-app", "sa-plan", "sa-terraform"])
    error_message = "Six accounts, one per job."
  }
  assert {
    condition     = alltrue([for name in keys(google_service_account.sa) : length(name) >= 6 && length(name) <= 30])
    error_message = "Google allows 6 to 30 characters for an account name."
  }
  # Only sa-prod writes prod. The other accounts that touch prod only read it.
  assert {
    condition     = toset([for key, grant in google_bigquery_dataset_iam_member.access : key if grant.dataset_id == "analytics_prod" && grant.role != "roles/bigquery.dataViewer"]) == toset(["sa-prod writes analytics_prod"])
    error_message = "Only sa-prod may write prod."
  }
  assert {
    condition     = !contains(keys(google_service_account_iam_member.github), "sa-app")
    error_message = "GitHub must not sign in as the app account."
  }
  # Without it Google refuses every call of the Terraform workflow's plan.
  assert {
    condition     = contains(keys(google_project_iam_member.roles), "sa-plan roles/serviceusage.serviceUsageConsumer")
    error_message = "sa-plan must be able to count its calls on the project."
  }
  assert {
    condition     = google_storage_bucket_iam_member.state["sa-plan"].role == "roles/storage.objectViewer"
    error_message = "sa-plan runs without a click, so it must not change the state."
  }
}

run "github_trust" {
  command = plan

  assert {
    condition     = strcontains(google_iam_workload_identity_pool_provider.github.attribute_condition, "assertion.repository_id == '1507668177'")
    error_message = "Only this repository, matched by its id."
  }
  assert {
    condition = alltrue([
      for part in ["assertion.ref == 'refs/heads/main'", "assertion.environment == 'production'"] :
      strcontains(google_iam_workload_identity_pool_provider.github.attribute_mapping["attribute.sa_prod"], part)
    ])
    error_message = "sa-prod needs main and the production environment."
  }
  assert {
    condition = alltrue([
      for part in ["assertion.ref == 'refs/heads/main'", "assertion.environment == 'infra'"] :
      strcontains(google_iam_workload_identity_pool_provider.github.attribute_mapping["attribute.sa_terraform"], part)
    ])
    error_message = "sa-terraform needs main and the infra environment."
  }
}
