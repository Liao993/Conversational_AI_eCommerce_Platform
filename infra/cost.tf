# The hard stop: BigQuery refuses queries above these amounts. The unit is MiB.
resource "google_service_usage_consumer_quota_override" "query_per_day" {
  provider = google-beta
  for_each = {
    project = { limit = "/d/project", mib = 30 * 1024 }
    user    = { limit = "/d/project/user", mib = 10 * 1024 }
  }

  service        = "bigquery.googleapis.com"
  metric         = urlencode("bigquery.googleapis.com/quota/query/usage")
  limit          = urlencode(each.value.limit)
  override_value = tostring(each.value.mib)
  # The new limit is far below the default, which Google refuses without this.
  force = true
}

# A budget only sends emails. It stops nothing.
resource "google_monitoring_notification_channel" "owner" {
  display_name = "Owner email"
  type         = "email"
  labels = {
    email_address = local.owner.email
  }
}

resource "google_billing_budget" "monthly" {
  billing_account = local.owner.billing_account
  display_name    = "conversational-ai-ecommerce"

  budget_filter {
    projects = ["projects/${data.google_project.this.number}"]
    # Otherwise free trial credits bring the cost to 0 and no alert is sent.
    credit_types_treatment = "EXCLUDE_ALL_CREDITS"
  }

  # No currency_code: the amount is in the currency of the billing account.
  amount {
    specified_amount {
      units = "1"
    }
  }

  dynamic "threshold_rules" {
    for_each = [0.5, 0.8, 0.9, 1]
    content {
      threshold_percent = threshold_rules.value
    }
  }

  all_updates_rule {
    monitoring_notification_channels = [google_monitoring_notification_channel.owner.id]
  }
}
