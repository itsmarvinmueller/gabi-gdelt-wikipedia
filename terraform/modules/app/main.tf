locals {
  namespace = "app"
  registry_secret_name = "docker-registry-secret"
}

resource "kubernetes_namespace" "app-namespace" {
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
}

resource "kubernetes_config_map" "app-client-code" {
  metadata { 
    name = "app-client-code" 
    namespace = local.namespace 
}
  data = {
    "app-client.py" = file("${path.module}/files/app-client.py")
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
      python_image = var.python_image
      secret_name = local.registry_secret_name
  })
  depends_on = [kubernetes_config_map.app-client-code]
}
