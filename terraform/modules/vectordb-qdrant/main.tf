locals {
    namespace = "qdrant"
}

resource "kubernetes_namespace" "qdrant-namespace" {
  metadata {
    name = local.namespace
  }
}

resource "helm_release" "qdrant" {
  name       = "qdrant"
  repository = "https://qdrant.github.io/qdrant-helm"
  chart      = "qdrant"
  version    = "1.16.3"
  namespace  = local.namespace

  values = [
    file("${path.module}/values/qdrant-values.yaml")
  ]
}