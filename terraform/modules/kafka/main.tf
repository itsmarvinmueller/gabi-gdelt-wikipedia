locals {
    namespace = "kafka"
    cluster_name = "gabi-kafka-cluster"
    connect_name = "gabi-kafka-connect-cluster"
    registry_secret_name = "docker-registry-secret"
    bootstrap_servers = "${local.cluster_name}-kafka-bootstrap.${local.namespace}.svc.cluster.local:9092"
    connect_address = "https://${local.connect_name}-connect-api.${local.namespace}.svc.cluster.local:8083"
}

resource "kubernetes_namespace" "kafka-namespace" {
  metadata {
    name = local.namespace
  }
}

resource "kubernetes_secret" "docker-registry" {
  metadata {
    name = local.registry_secret_name
    namespace = local.namespace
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
  depends_on = [kubernetes_namespace.kafka-namespace]
}

resource "kubernetes_config_map" "kafka-metrics" {
  metadata {
    name = "kafka-metrics-config"
    namespace = local.namespace
    labels = { app = "strimzi" }
  }

  data = {
    "metrics-config.yml" = file("${path.module}/manifests/kafka-metrics.yaml")
  }

  depends_on = [kubernetes_namespace.kafka-namespace]
}

resource "kubernetes_config_map" "kafka-connect-metrics" {
  metadata {
    name = "kafka-connect-metrics-config"
    namespace = local.namespace
    labels = { app = "strimzi" }
  }

  data = {
    "metrics-config.yml" = file("${path.module}/manifests/kafka-connect-metrics.yaml")
  }

  depends_on = [kubernetes_namespace.kafka-namespace]
}

resource "helm_release" "strimzi-operator" {
  name = "strimzi-kafka-operator"
  repository = "https://strimzi.io/charts/"
  chart = "strimzi-kafka-operator"
  namespace = local.namespace
  version = "0.48.0"
  wait = true
  values = [
    file("${path.module}/values/strimzi-kafka-operator-values.yaml")
  ]
  depends_on = [kubernetes_namespace.kafka-namespace]
}

resource "kubectl_manifest" "kafka-monitor" {
  yaml_body = templatefile("${path.module}/manifests/kafka-pod-monitor.yaml", {
    namespace = local.namespace
    cluster_name = local.cluster_name
  })
  depends_on = [helm_release.strimzi-operator]
}

resource "kubectl_manifest" "kafka-connect-monitor" {
  yaml_body = templatefile("${path.module}/manifests/kafka-connect-pod-monitor.yaml", {
    namespace = local.namespace
    connect_name = local.connect_name
  })
  depends_on = [helm_release.strimzi-operator]
}

resource "kubectl_manifest" "kafka-nodepool" {
  yaml_body = templatefile("${path.module}/manifests/kafka-nodepool.yaml", {
    namespace = local.namespace
    cluster_name = local.cluster_name
  })
  depends_on = [helm_release.strimzi-operator]
}

resource "kubectl_manifest" "kafka-cluster" {
  yaml_body = templatefile("${path.module}/manifests/kafka-cluster.yaml", {
    namespace = local.namespace
    cluster_name = local.cluster_name
  })
  depends_on = [
    kubectl_manifest.kafka-nodepool,
    kubernetes_config_map.kafka-metrics,
    kubernetes_config_map.kafka-connect-metrics
    ]
}

resource "kubectl_manifest" "kafka-connect" {
  yaml_body = templatefile("${path.module}/manifests/kafka-connect.yaml", {
    namespace = local.namespace
    cluster_name = local.cluster_name
    connect_name = local.connect_name
    connect_image_url = var.sse_connect_image
    secret_name = local.registry_secret_name
  })
  depends_on = [kubectl_manifest.kafka-cluster]
}

resource "helm_release" "kafbat-ui" {
  name = "kafbat-ui"
  repository = "https://kafbat.github.io/helm-charts"
  chart = "kafka-ui"
  namespace = local.namespace
  version = "1.5.3"
  wait = true
  values = [
    templatefile("${path.module}/values/kafbat-kafka-ui-values.yaml", {
      kafka_bootstrap_server = local.bootstrap_servers
      connect_address = local.connect_address
      schema_registry_url = var.schema_registry_url
    })
  ]
  depends_on = [kubectl_manifest.kafka-connect]
}
