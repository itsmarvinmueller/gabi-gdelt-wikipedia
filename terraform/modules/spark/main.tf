locals {
    namespace = "spark"
}

resource "kubernetes_namespace" "spark-namespace" {
  metadata {
    name = local.namespace
  }
}

resource "helm_release" "spark-operator" {
  name = "spark-operator"
  repository = "https://kubeflow.github.io/spark-operator"
  chart = "spark-operator"
  version = "2.4.0"
  namespace = local.namespace
  wait = true
  values = [
    templatefile("${path.module}/values/spark-operator-values.yaml", {
      namespace = local.namespace
    })
  ]
  depends_on = [kubernetes_namespace.spark-namespace]
}