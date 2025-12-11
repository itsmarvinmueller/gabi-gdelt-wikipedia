locals {
  export_topic_name = "gdelt.export"
  mentions_topic_name = "gdelt.mentions"
}

resource "kubernetes_config_map" "gdelt-scripts" {
  metadata {
    name      = "gdelt-ingest-scripts"
    namespace = var.namespace
  }

  data = {
    "ingest.py" = file("${path.module}/files/ingest.py")
    "requirements.txt" = file("${path.module}/files/requirements.txt")
  }
}

resource "kubectl_manifest" "gdelt-export-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.namespace
    cluster_name = var.cluster_name
    topic_name = local.export_topic_name
  })
}

resource "kubectl_manifest" "gdelt-mentions-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.namespace
    cluster_name = var.cluster_name
    topic_name = local.mentions_topic_name
  })
}

resource "kubectl_manifest" "gdelt-export-deployment" {
  yaml_body = templatefile("${path.module}/manifests/gdelt-ingestion.yaml", {
    namespace = var.namespace
    type = "export"
    kafka_bootstrap_servers = var.kafka_bootstrap_servers
    apicurio_registry_url = var.apicurio_registry_url
    schema_artifact_id = var.export_schema_artifact_id
    topic_name = local.export_topic_name
    config_map_name = kubernetes_config_map.gdelt-scripts.metadata[0].name
  })
}

resource "kubectl_manifest" "gdelt-mentions-deployment" {
  yaml_body = templatefile("${path.module}/manifests/gdelt-ingestion.yaml", {
    namespace = var.namespace
    type = "mentions"
    kafka_bootstrap_servers = var.kafka_bootstrap_servers
    apicurio_registry_url = var.apicurio_registry_url
    schema_artifact_id = var.mentions_schema_artifact_id
    topic_name = local.mentions_topic_name
    config_map_name = kubernetes_config_map.gdelt-scripts.metadata[0].name
  })
}
