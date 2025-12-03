resource "helm_release" "loki" {
  name       = "loki"
  repository = "https://grafana.github.io/helm-charts"
  chart      = "loki-stack"
  version    = "2.10.3"
  namespace  = var.namespace

  values = [
    file("${path.module}/values/loki-stack-values.yaml")
  ]
}