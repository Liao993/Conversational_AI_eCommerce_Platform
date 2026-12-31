# GitHub Actions signs in with a short-lived token. There is no key file.

locals {
  # When each account may be used. Every part checks its own claim of GitHub's token.
  on_branch      = "assertion.event_name in ['push', 'workflow_dispatch']"
  on_main        = "${local.on_branch} && assertion.ref == 'refs/heads/main'"
  no_environment = "!has(assertion.environment)"

  github_accounts = {
    sa-dev       = "${local.on_branch} && ${local.no_environment}"
    sa-ci-pr     = "assertion.event_name == 'pull_request' && ${local.no_environment}"
    sa-prod      = "${local.on_main} && has(assertion.environment) && assertion.environment == 'production'"
    sa-plan      = "${local.on_main} && ${local.no_environment}"
    sa-terraform = "${local.on_main} && has(assertion.environment) && assertion.environment == 'infra'"
  }
}

resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "github"
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"

  # Ids, not names: a repo that is recreated under the same name is not trusted.
  attribute_condition = "assertion.repository_id == '${local.repository.id}' && assertion.repository_owner_id == '${local.repository.owner_id}'"

  attribute_mapping = merge(
    # The usual "assertion.sub" can pass Google's limit of 127 bytes with a long branch name.
    { "google.subject" = "assertion.repository_id + ':' + assertion.run_id" },
    { for account, rule in local.github_accounts :
    "attribute.${replace(account, "-", "_")}" => "${rule} ? 'yes' : 'no'" },
  )

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account_iam_member" "github" {
  for_each = local.github_accounts

  service_account_id = google_service_account.sa[each.key].name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.${replace(each.key, "-", "_")}/yes"
}
