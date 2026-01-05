locals {
  namespace = "embedder"
  matches_topic_name = "data.matches"
}

resource "kubernetes_namespace" "qdrant-namespace" {
  metadata {
    name = local.namespace
  }
}

resource "kubectl_manifest" "wiki-gdelt-matches-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.kafka-topic-namespace
    cluster_name = var.cluster_name
    topic_name = local.matches_topic_name
  })
}

resource "kubectl_manifest" "embedder-deploy" {
    yaml_body = templatefile("${path.module}/manifests/deploy-embedder.yaml", { 
        namespace = local.namespace 
        kafka_bootstrap_servers = var.kafka_bootstrap_servers
        schema_registry_url = var.schema_registry_url
        qdrant_url = var.qdrant_url
        wikimedia_topic_name = var.wikimedia_topic_name
        gdelt_exports_topic_name = var.gdelt_exports_topic_name
        matches_topic_name = local.matches_topic_name
        })
}

resource "kubernetes_config_map" "embedder-code" {
  metadata { 
    name = "embedder-code" 
    namespace = local.namespace 
}
  data = {
    "embedder.py"      = file("${path.module}/files/embedder.py")
    "requirements.txt" = file("${path.module}/files/requirements.txt")
  }
}