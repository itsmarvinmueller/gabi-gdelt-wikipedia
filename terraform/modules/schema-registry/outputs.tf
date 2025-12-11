output "registry_url" {
  description = "The URL of the Apicurio Registry service."
  value = local.registry_url
}

output "wikimedia_schema_artifact_id" {
  description = "The schema artifact ID for Wikimedia data."
  value = local.wikimedia_schema_artifact_id
}

output "gdelt_export_schema_artifact_id" {
  description = "The schema artifact ID for GDELT export data."
  value = local.gdelt_export_schema_artifact_id
}

output "gdelt_mentions_schema_artifact_id" {
  description = "The schema artifact ID for GDELT mentions data."
  value = local.gdelt_mentions_schema_artifact_id
}