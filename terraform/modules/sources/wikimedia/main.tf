locals {
    wikimedia_topic = "wikimedia.recentchange"
    wikimedia_topic_raw = "wikimedia.recentchange.raw"
}

resource "kubectl_manifest" "wikimedia-topic-raw" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.namespace
    cluster_name = var.cluster_name
    topic_name = local.wikimedia_topic_raw
  })
}

resource "kubectl_manifest" "wikimedia-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.namespace
    cluster_name = var.cluster_name
    topic_name = local.wikimedia_topic
  })
}

resource "kubectl_manifest" "wikimedia-connector" {
  yaml_body = templatefile("${path.module}/manifests/sse-connector.yaml", {
    namespace = var.namespace
    connect_name = var.connect_name
    topic_name = local.wikimedia_topic_raw
    apicurio_registry_url = var.apicurio_registry_url
  })
  depends_on = [kubectl_manifest.wikimedia-topic-raw]
}