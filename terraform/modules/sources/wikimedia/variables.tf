variable "namespace" {
  description = "The Kubernetes namespace where the Wikimedia kafka resources will be deployed."
  type = string
}

variable "cluster_name" {
  description = "The name of the Kafka cluster where the Wikimedia topic will be created."
  type = string
}

variable "connect_name" {
  description = "The name of the Kafka Connect cluster where the Wikimedia connector will be deployed."
	type = string
}

variable "apicurio_registry_url" {
  description = "The URL of the Apicurio Registry service."
  type = string
}