# One account per job, so a mistake in one place can't reach the others.
resource "google_service_account" "sa" {
  for_each = {
    sa-dev       = "Writes dev"
    sa-ci-pr     = "Pull requests: temporary datasets, reads prod"
    sa-prod      = "Writes prod"
    sa-app       = "The app: reads prod"
    sa-plan      = "Reads the setup to show a Terraform change"
    sa-terraform = "Makes a Terraform change"
  }

  account_id   = each.key
  display_name = each.value
}

locals {
  member = { for name, account in google_service_account.sa : name => "serviceAccount:${account.email}" }

  project_roles = {
    sa-dev = ["roles/bigquery.jobUser"]
    # bigquery.user can create a dataset, and owns only the ones it created.
    sa-ci-pr = ["roles/bigquery.user"]
    sa-prod  = ["roles/bigquery.jobUser"]
    sa-app   = ["roles/bigquery.jobUser"]
    # No basic "viewer" role: BigQuery would let it read the data.
    sa-plan = [
      "roles/bigquery.metadataViewer",
      "roles/browser",
      "roles/iam.securityReviewer",
      "roles/iam.workloadIdentityPoolViewer",
      "roles/monitoring.viewer",
      # The provider counts each call on the project, which needs "services.use".
      "roles/serviceusage.serviceUsageConsumer",
      "roles/serviceusage.serviceUsageViewer",
    ]
    sa-terraform = [
      "roles/bigquery.admin",
      "roles/iam.serviceAccountAdmin",
      "roles/iam.workloadIdentityPoolAdmin",
      "roles/monitoring.notificationChannelEditor",
      "roles/resourcemanager.projectIamAdmin",
      "roles/servicemanagement.quotaAdmin",
      "roles/serviceusage.serviceUsageAdmin",
    ]
  }

  dataset_grants = {
    "sa-dev writes analytics_dev"   = { account = "sa-dev", dataset = "analytics_dev", role = "roles/bigquery.dataEditor" }
    "sa-prod writes analytics_prod" = { account = "sa-prod", dataset = "analytics_prod", role = "roles/bigquery.dataEditor" }
    "sa-ci-pr reads analytics_prod" = { account = "sa-ci-pr", dataset = "analytics_prod", role = "roles/bigquery.dataViewer" }
    "sa-app reads analytics_prod"   = { account = "sa-app", dataset = "analytics_prod", role = "roles/bigquery.dataViewer" }
  }

  # The budget belongs to the billing account, not to the project.
  billing_roles = {
    sa-plan      = "roles/billing.viewer"
    sa-terraform = "roles/billing.costsManager"
  }

  state_bucket_roles = {
    sa-plan      = "roles/storage.objectViewer" # reads the state only, plans without a lock
    sa-terraform = "roles/storage.admin"
  }
}

resource "google_project_iam_member" "roles" {
  for_each = merge([
    for account, roles in local.project_roles : {
      for role in roles : "${account} ${role}" => { account = account, role = role }
    }
  ]...)

  project = local.project_id
  role    = each.value.role
  member  = local.member[each.value.account]
}

resource "google_bigquery_dataset_iam_member" "access" {
  for_each = local.dataset_grants

  dataset_id = google_bigquery_dataset.analytics[each.value.dataset].dataset_id
  role       = each.value.role
  member     = local.member[each.value.account]
}

resource "google_billing_account_iam_member" "budget" {
  for_each = local.billing_roles

  billing_account_id = local.owner.billing_account
  role               = each.value
  member             = local.member[each.key]
}

resource "google_storage_bucket_iam_member" "state" {
  for_each = local.state_bucket_roles

  bucket = "conversational-ai-ecommerce-tfstate"
  role   = each.value
  member = local.member[each.key]
}
