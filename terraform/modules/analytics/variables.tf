variable "namespace" {
    description = "The Kubernetes namespace to deploy the analytics jobs into."
    type = string
}

variable "kafka_bootstrap_server" {
    description = "The Kafka bootstrap server address."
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
    description = "The URL of the schema registry."
    type = string
}

variable "registry_username" {
  description = "The username for the GitLab Docker registry."
  type = string
}

variable "registry_token" {
  description = "The token for the GitLab Docker registry."
  type = string
}

variable "registry_base_url" {
  description = "The base URL for the GitLab instance."
  type = string
}

variable "spark_image" {
  description = "The image URL for the Spark image."
  type = string
}

variable "wikimedia_topic_raw" {
  description = "The Kafka topic for raw Wikimedia data."
  type = string
}

variable "wikimedia_topic_clean" {
  description = "The Kafka topic for cleaned Wikimedia data."
  type = string
}

variable "gdelt_mentions_topic" {
  description = "The Kafka topic for gdelt mentions."
  type = string
}

variable "gdelt_exports_topic" {
  description = "The Kafka topic for gdelt exports."
  type = string
}

variable "wikimedia_schema_artifact_id" {
  description = "The schema artifact ID for Wikimedia data."
  type = string
}

variable "qdrant_url" {
  description = "The URL for the Qdrant vector database."
  type = string
}

variable "redis_host" {
    description = "The hostname of the Redis server."
    type = string
}

variable "redis_port" {
    description = "The port number of the Redis server."
    type = string
}   

variable "redis_db" {
    description = "The Redis database number."
    type = string
}