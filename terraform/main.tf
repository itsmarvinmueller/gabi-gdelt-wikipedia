module "kafka" {
  source = "./modules/kafka"
  
  registry_username = var.registry_username
  registry_token = var.registry_token
  registry_base_url = var.registry_base_url
  sse_connect_image = var.sse_connect_image
  schema_registry_url = module.schema-registry.registry_url
}

module "source-wikimedia" {
  source = "./modules/sources/wikimedia"

  namespace = module.kafka.namespace
  cluster_name = module.kafka.cluster_name
  connect_name = module.kafka.connect_name
  apicurio_registry_url = module.schema-registry.registry_url

  depends_on = [module.kafka, module.schema-registry]
}

module "source-gdelt" {
  source = "./modules/sources/gdelt"

  namespace = module.kafka.namespace
  kafka_bootstrap_servers = module.kafka.bootstrap_servers
  cluster_name = module.kafka.cluster_name
  apicurio_registry_url = module.schema-registry.registry_url
  export_schema_artifact_id = module.schema-registry.gdelt_export_schema_artifact_id
  mentions_schema_artifact_id = module.schema-registry.gdelt_mentions_schema_artifact_id

  depends_on = [module.kafka, module.schema-registry]
}

module "spark" {
  source = "./modules/spark"

  kafka_bootstrap_servers = module.kafka.bootstrap_servers
  depends_on = [module.monitoring-stack]
}

module "spark-jobs" {
  source = "./modules/analytics"

  namespace = module.spark.namespace
  kafka_bootstrap_server = module.kafka.bootstrap_servers
  cluster_name = module.kafka.cluster_name
  kafka-topic-namespace = module.kafka.namespace
  registry_username = var.registry_username
  registry_token = var.registry_token
  registry_base_url = var.registry_base_url
  spark_image = var.spark_image
  wikimedia_topic_raw = module.source-wikimedia.topic_name_raw
  wikimedia_topic_clean = module.source-wikimedia.topic_name
  schema_registry_url = module.schema-registry.registry_url
  gdelt_mentions_topic = module.source-gdelt.mentions_topic_name
  gdelt_exports_topic = module.source-gdelt.export_topic_name
  matches_topic = module.embedder.matches_topic_name
  wikimedia_schema_artifact_id = module.schema-registry.wikimedia_schema_artifact_id
  depends_on = [module.spark, module.kafka, module.source-wikimedia, module.source-gdelt, module.schema-registry]
}

module "monitoring-stack" {
  source = "./modules/monitoring-stack"
}

module "schema-registry" {
  source = "./modules/schema-registry"
  kafka_bootstrap_server = module.kafka.bootstrap_servers
}

module "logging-stack" {
  source = "./modules/logging-stack"
  namespace = module.monitoring-stack.namespace
  depends_on = [module.monitoring-stack]
}

module "vectordb" {
  source    = "./modules/vectordb-qdrant"
}

module "embedder" {
  source = "./modules/embedder"
  kafka_bootstrap_servers = module.kafka.bootstrap_servers
  schema_registry_url = module.schema-registry.registry_url
  qdrant_url = module.vectordb.qdrant_url
  wikimedia_topic_name = module.source-wikimedia.topic_name
  gdelt_exports_topic_name = module.source-gdelt.export_topic_name
  cluster_name = module.kafka.cluster_name
  kafka-topic-namespace = module.kafka.namespace
  depends_on = [module.kafka, module.schema-registry, module.vectordb, module.source-gdelt, module.source-wikimedia]
} 

module "app" {
  source = "./modules/app"
  kafka_bootstrap_servers = module.kafka.bootstrap_servers
  mentions_stats_topic = module.spark-jobs.mentions_stats_topic
  matches_stats_topic = module.spark-jobs.matches_stats_topic
  depends_on = [module.kafka, module.spark-jobs]
}