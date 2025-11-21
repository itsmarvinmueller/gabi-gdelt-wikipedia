locals {
    namespace = "monitoring"
}

resource "kubernetes_namespace" "monitoring-namespace" {
    metadata {
        name = local.namespace
    }
}

resource "helm_release" "prometheus-stack" {
  name = "prometheus-stack"
  repository = "https://prometheus-community.github.io/helm-charts"
  chart = "kube-prometheus-stack"
  version = "79.6.1" 
  namespace = local.namespace
  wait = false 
  values = [
    file("${path.module}/values/prometheus-stack-values.yaml")
  ]
  depends_on = [kubernetes_namespace.monitoring-namespace]
}


resource "kubernetes_config_map" "grafana-dashboards" {
  for_each = fileset("${path.module}/dashboards", "*.json")

  metadata {
    name      = "grafana-dashboard-${trimsuffix(each.value, ".json")}"
    namespace = local.namespace
    labels = {
      grafana_dashboard = "1"
    }
  }

  data = {
    "${each.value}" = file("${path.module}/dashboards/${each.value}")
  }
}
