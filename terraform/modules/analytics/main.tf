resource "kubectl_manifest" "test-spark-job" {
    yaml_body = templatefile("${path.module}/manifests/test-spark-job.yaml", {
        namespace = var.namespace
    })
}

resource "kubernetes_config_map" "spark-wikimedia-etl-script" {
  metadata {
    name      = "spark-wikimedia-etl-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = templatefile("${path.module}/pyspark/transform-raw-wikimedia-data.py", {
      bootstrap_server = var.kafka_bootstrap_server,
      schema_registry_url = var.schema_registry_url,
      wikimedia_topic_raw = var.wikimedia_topic_raw,
      wikimedia_topic_clean = var.wikimedia_topic_clean,
      wikimedia_schema_artifact_id = var.wikimedia_schema_artifact_id,
    })
  }
}

resource "kubectl_manifest" "spark-wikimedia-etl-job" {
  yaml_body = templatefile("${path.module}/manifests/wikimedia-etl-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.spark-wikimedia-etl-script.metadata[0].name,
  })

  depends_on = [
    kubernetes_config_map.spark-wikimedia-etl-script
  ]
}