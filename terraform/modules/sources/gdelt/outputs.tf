output "export_topic_name" {
  description = "The name of the Kafka topic for GDELT Export data"
  value       = local.export_topic_name
}

output "mentions_topic_name" {
  description = "The name of the Kafka topic for GDELT Mentions data"
  value       = local.mentions_topic_name
}