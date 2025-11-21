locals {
    wikimedia_topic = "wikimedia.recentchange"
}

resource "kubectl_manifest" "wikimedia_topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.namespace
    cluster_name = var.cluster_name
    topic_name = local.wikimedia_topic
  })
}

resource "kubectl_manifest" "wikimedia_connector" {
  yaml_body = templatefile("${path.module}/manifests/sse-connector.yaml", {
    namespace = var.namespace
    connect_name = var.connect_name
    topic_name = local.wikimedia_topic
  })
  depends_on = [kubectl_manifest.wikimedia_topic]
}