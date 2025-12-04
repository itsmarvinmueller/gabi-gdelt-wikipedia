output "topic_name_raw" {
  description = "The name of the Wikimedia recent changes raw Kafka topic."
  value = local.wikimedia_topic_raw
}

output "topic_name" {
  description = "The name of the Wikimedia recent changes Kafka topic."
  value = local.wikimedia_topic
}