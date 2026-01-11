locals {
  namespace = "app"
}

resource "kubernetes_namespace" "app-namespace" {
  metadata {
    name = local.namespace
  }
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

resource "kubectl_manifest" "app-client-deploy" {
  yaml_body = templatefile("${path.module}/manifests/deploy-app-client.yaml", {
      namespace = local.namespace
      redis_host = var.redis_host
      redis_port = var.redis_port
      redis_db = var.redis_db
      config_map_name = kubernetes_config_map.app-client-code.metadata[0].name
  })
  depends_on = [kubernetes_config_map.app-client-code]
}
