locals {
  registry_secret_name = "docker-registry-secret"
  mentions_stats_topic = "stats.gdelt.mentions"
  matches_stats_topic = "stats.matches"
  matches_topic_name = "data.matches"
  exports_stats_topic = "stats.gdelt.exports"
}

resource "kubernetes_secret" "docker-registry" {
  metadata {
    name = local.registry_secret_name
    namespace = var.namespace
  }

  type = "kubernetes.io/dockerconfigjson"

  data = {
    ".dockerconfigjson" = jsonencode({
      auths = {
        "${var.registry_base_url}:5000" = {
          auth = base64encode("${var.registry_username}:${var.registry_token}")
        }
      }
    })
  }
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
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,
  })

  depends_on = [
    kubernetes_config_map.spark-wikimedia-etl-script, kubernetes_secret.docker-registry
  ]
}

resource "kubernetes_config_map" "embedder-script" {
  metadata {
    name      = "embedder-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = file("${path.module}/pyspark/embedder.py")
  }
}

resource "kubectl_manifest" "wiki-gdelt-matches-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.kafka-topic-namespace
    cluster_name = var.cluster_name
    topic_name = local.matches_topic_name
  })
}

resource "kubectl_manifest" "embedder-job" {
  yaml_body = templatefile("${path.module}/manifests/embedder-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.embedder-script.metadata[0].name,
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,

    kafka_bootstrap_servers = var.kafka_bootstrap_server
    schema_registry_url = var.schema_registry_url
    matches_topic_name = local.matches_topic_name
    wikimedia_topic_name = var.wikimedia_topic_clean
    gdelt_exports_topic_name = var.gdelt_exports_topic
    qdrant_url = var.qdrant_url
  })

  depends_on = [
    kubernetes_config_map.embedder-script, kubernetes_secret.docker-registry
  ]
}

resource "kubernetes_config_map" "spark-mentions-stats-script" {
  metadata {
    name      = "spark-mentions-stats-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = file("${path.module}/pyspark/mentions-stats.py")
  }
}

resource "kubectl_manifest" "mentions-stats-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.kafka-topic-namespace,
    cluster_name = var.cluster_name
    topic_name = local.mentions_stats_topic
  })
}

resource "kubectl_manifest" "spark-mentions-stats-job" {
  yaml_body = templatefile("${path.module}/manifests/mentions-stats-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.spark-mentions-stats-script.metadata[0].name,
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,

    kafka_bootstrap_servers = var.kafka_bootstrap_server,
    schema_registry_compat = var.schema_registry_url,
    gdelt_mentions_topic = var.gdelt_mentions_topic,
    mentions_stats_topic = local.mentions_stats_topic
  })

  depends_on = [
    kubernetes_config_map.spark-mentions-stats-script, kubernetes_secret.docker-registry
  ]
}

resource "kubernetes_config_map" "spark-matches-stats-script" {
  metadata {
    name      = "spark-matches-stats-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = file("${path.module}/pyspark/matches-stats.py")
  }
}

resource "kubectl_manifest" "matches-stats-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.kafka-topic-namespace
    cluster_name = var.cluster_name
    topic_name = local.matches_stats_topic
  })
}

resource "kubectl_manifest" "spark-matches-stats-job" {
  yaml_body = templatefile("${path.module}/manifests/matches-stats-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.spark-matches-stats-script.metadata[0].name,
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,

    kafka_bootstrap_servers = var.kafka_bootstrap_server,
    schema_registry_compat = var.schema_registry_url,
    matches_topic = local.matches_topic_name,
    matches_stats_topic = local.matches_stats_topic,
    wiki_topic = var.wikimedia_topic_clean,
    gdelt_topic = var.gdelt_exports_topic
  })

  depends_on = [
    kubernetes_config_map.spark-matches-stats-script, kubernetes_secret.docker-registry
  ]
}

resource "kubernetes_config_map" "spark-exports-stats-script" {
  metadata {
    name      = "spark-exports-stats-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = file("${path.module}/pyspark/exports-stats.py")
  }
}

resource "kubectl_manifest" "exports-stats-topic" {
  yaml_body = templatefile("${path.module}/manifests/kafka-topic.yaml", {
    namespace = var.kafka-topic-namespace
    cluster_name = var.cluster_name
    topic_name = local.exports_stats_topic
  })
}

resource "kubectl_manifest" "spark-exports-stats-job" {
  yaml_body = templatefile("${path.module}/manifests/exports-stats-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.spark-exports-stats-script.metadata[0].name,
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,

    kafka_bootstrap_servers = var.kafka_bootstrap_server,
    schema_registry_compat = var.schema_registry_url,
    gdelt_exports_topic = var.gdelt_exports_topic,
    exports_stats_topic = local.exports_stats_topic
  })

  depends_on = [
    kubernetes_config_map.spark-exports-stats-script, kubernetes_secret.docker-registry
  ]
}

resource "kubernetes_config_map" "kafka-to-redis-script" {
  metadata {
    name      = "kafka-to-redis-script"
    namespace = var.namespace
  }
  data = {
    "processor.py" = file("${path.module}/pyspark/kafka-to-redis.py")
  }
}

resource "kubectl_manifest" "kafka-to-redis-job" {
  yaml_body = templatefile("${path.module}/manifests/kafka-to-redis-job.yaml", {
    namespace = var.namespace,
    config_map_name = kubernetes_config_map.kafka-to-redis-script.metadata[0].name,
    spark_image_url = var.spark_image,
    secret_name = local.registry_secret_name,

    kafka_bootstrap_servers = var.kafka_bootstrap_server,
    redis_host = var.redis_host
    redis_port = var.redis_port
    redis_db = var.redis_db
    mentions_stats_topic = local.mentions_stats_topic
    matches_stats_topic = local.matches_stats_topic
    exports_stats_topic = local.exports_stats_topic
  })

  depends_on = [
    kubernetes_config_map.kafka-to-redis-script, kubernetes_secret.docker-registry
  ]
}
