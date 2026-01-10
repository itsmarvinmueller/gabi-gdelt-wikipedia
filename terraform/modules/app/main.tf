locals {
  namespace = "app"
  redis_host = "redis-master.${local.namespace}.svc.cluster.local"
  redis_port = "6379"
  redis_db = "0"
}

resource "kubernetes_namespace" "app-namespace" {
  metadata {
    name = local.namespace
  }
}

resource "helm_release" "redis" {
  name       = "redis"
  repository = "https://charts.bitnami.com/bitnami"
  chart      = "redis"
  version    = "24.1.0"
  namespace  = local.namespace
  wait = true
  values = [
    templatefile("${path.module}/values/redis-values.yaml", {
      namespace = local.namespace
    })
  ]
  depends_on = [kubernetes_namespace.app-namespace]
}

resource "kubectl_manifest" "kafka-to-redis-deploy" {
  yaml_body = templatefile("${path.module}/manifests/deploy-kafka-to-redis.yaml", {
      namespace = local.namespace 
      kafka_bootstrap_servers = var.kafka_bootstrap_servers
      redis_host = local.redis_host
      redis_port = local.redis_port
      redis_db = local.redis_db
      mentions_stats_topic = var.mentions_stats_topic
      matches_stats_topic = var.matches_stats_topic
      exports_stats_topic = var.exports_stats_topic
  })
  depends_on = [helm_release.redis, kubernetes_config_map.kafka-to-redis-code]
}

resource "kubernetes_config_map" "kafka-to-redis-code" {
  metadata { 
    name = "kafka-to-redis-code" 
    namespace = local.namespace 
}
  data = {
    "kafka-to-redis.py" = file("${path.module}/files/kafka-to-redis.py")
    "requirements.txt"  = file("${path.module}/files/requirements-k2r.txt")
  }
  depends_on = [kubernetes_namespace.app-namespace]
}

resource "kubectl_manifest" "app-client-deploy" {
  yaml_body = templatefile("${path.module}/manifests/deploy-app-client.yaml", {
      namespace = local.namespace
      redis_host = local.redis_host
      redis_port = local.redis_port
      redis_db = local.redis_db
  })
  depends_on = [helm_release.redis, kubernetes_config_map.app-client-code]
}

resource "kubernetes_config_map" "app-client-code" {
  metadata { 
    name = "app-client-code" 
    namespace = local.namespace 
}
  data = {
    "app-client.py" = file("${path.module}/files/app-client.py")
    "requirements.txt"  = file("${path.module}/files/requirements-client.txt")
  }
  depends_on = [kubernetes_namespace.app-namespace]
}
