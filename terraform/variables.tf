variable "kubeconfig" {
  description = "The path to the kubeconfig file to access the Kubernetes cluster."
  type        = string
  default     = "~/.kube/config"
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
  description = "The base URL for the GitLab instance"
  type = string
}

variable "sse_connect_image" {
  description = "The image URL for the SSE Kafka Connect image"
  type = string
}

variable "spark_image" {
  description = "The image URL for the Spark image"
  type = string
}

variable "python_image" {
  description = "The image URL for the Python image"
  type = string
}