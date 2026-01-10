variable "kafka_bootstrap_servers" {
    description = "The Kafka bootstrap server address."
    type = string
}

variable "mentions_stats_topic" {
    description = "The name of the mentions stats topic."
    type = string
}

variable "matches_stats_topic" {
    description = "The name of the matches stats topic."
    type = string
}

variable "exports_stats_topic" {
    description = "The name of the exports stats topic."
    type = string
}
