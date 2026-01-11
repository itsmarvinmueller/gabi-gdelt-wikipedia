locals {
  namespace = "redis"
  redis_host = "redis-master.${local.namespace}.svc.cluster.local"
  redis_port = "6379"
  redis_db = "0"
}

resource "kubernetes_namespace" "redis-namespace" {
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
  depends_on = [kubernetes_namespace.redis-namespace]
}