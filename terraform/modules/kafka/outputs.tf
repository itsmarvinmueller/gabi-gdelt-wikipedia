output "bootstrap_servers" {
  description = "Internal Kafka Bootstrap Servers URL."
  value = local.bootstrap_servers
}

output "connect_address" {
  description = "Kafka Connect REST API address."
  value = local.connect_address
}

output "namespace" {
  description = "The name of the created Kafka namespace."
  value = local.namespace
}

output "cluster_name" {
  description = "The name of the created Kafka cluster."
  value = local.cluster_name
}

output "connect_name" {
  description = "The name of the Kafka Connect instance."
  value = local.connect_name
}