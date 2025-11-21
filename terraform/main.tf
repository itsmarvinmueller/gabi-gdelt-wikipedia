module "kafka" {
  source = "./modules/kafka"
  
  registry_username = var.registry_username
  registry_token = var.registry_token
  registry_base_url = var.registry_base_url
  sse_connect_image = var.sse_connect_image
}

module "source-wikimedia" {
  source = "./modules/sources/wikimedia"

  namespace = module.kafka.namespace
  cluster_name = module.kafka.cluster_name
  connect_name = module.kafka.connect_name

  depends_on = [module.kafka]
}

module "spark" {
  source = "./modules/spark"

  kafka_bootstrap_servers = module.kafka.bootstrap_servers
}

module "spark-jobs" {
  source = "./modules/analytics"

  namespace = module.spark.namespace
  depends_on = [module.spark]
}

module "monitoring-stack" {
  source = "./modules/monitoring-stack"
}