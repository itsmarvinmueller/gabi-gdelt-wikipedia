variable "kafka_bootstrap_servers" {
  description = "The bootstrap servers for the Kafka cluster."
  type = string
}

variable "cluster_name" {
  description = "The name of the Kafka cluster where the matches topic will be created."
  type = string
}

variable "kafka-topic-namespace" {
  description = "The Kubernetes namespace for Kafka topics."
  type = string
}

variable "schema_registry_url" {
  description = "The URL for the Schema Registry service."
  type = string
}

variable "qdrant_url" {
  description = "The URL for the Qdrant service."
  type = string
}

variable "wikimedia_topic_name" {
  description = "The Kafka topic name for Wikimedia recent changes."
  type = string
}

variable "gdelt_exports_topic_name" {
  description = "The Kafka topic name for GDELT exports."
  type = string
}
