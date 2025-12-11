variable "namespace" {
  description = "The Kubernetes namespace where the Wikimedia kafka resources will be deployed."
  type = string
}

variable "kafka_bootstrap_servers" {
  description = "Kafka bootstrap servers for the GDELT ingestion."
  type        = string
}

variable "cluster_name" {
  description = "The name of the Kafka cluster where the Wikimedia topic will be created."
  type = string
}

variable "apicurio_registry_url" {
  description = "URL for the Apicurio schema registry."
  type        = string
}

variable "export_schema_artifact_id" {
  description = "Schema artifact ID for GDELT export."
  type        = string
}

variable "mentions_schema_artifact_id" {
  description = "Schema artifact ID for GDELT mentions."
  type        = string
}