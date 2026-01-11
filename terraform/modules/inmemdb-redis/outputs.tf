output "redis_host" {
    description = "The hostname of the Redis server."
    value = local.redis_host
}

output "redis_port" {
    description = "The port number of the Redis server."
    value = local.redis_port
}   

output "redis_db" {
    description = "The Redis database number."
    value = local.redis_db
}