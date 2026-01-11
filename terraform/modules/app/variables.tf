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

variable "python_image" {
    description = "The Docker image URL for the Python environment."
    type        = string
}
