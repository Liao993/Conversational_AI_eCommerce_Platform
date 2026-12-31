resource "google_bigquery_dataset" "analytics" {
  for_each = {
    # A dev table that nobody rebuilt for 180 days disappears. One dbt run brings it back.
    analytics_dev  = 180 * 24 * 60 * 60 * 1000
    analytics_prod = null
  }

  dataset_id                  = each.key
  location                    = "US" # the location of the public source data
  default_table_expiration_ms = each.value

  lifecycle {
    prevent_destroy = true
  }
}
