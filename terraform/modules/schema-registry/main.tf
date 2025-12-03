locals {
    namespace = "schema-registry"
}

resource "kubernetes_namespace" "schema-registry-namespace" {
  metadata {
    name = local.namespace
  }
}

terraform {
  required_providers {
    kubernetes = { source = "hashicorp/kubernetes" }
  }
}

resource "kubernetes_service" "apicurio" {
  metadata {
    name      = "apicurio-registry-service"
    namespace = local.namespace
    labels = {
      app = "apicurio-registry"
    }
  }
  spec {
    selector = {
      app = "apicurio-registry"
    }
    port {
      port        = 8080
      target_port = 8080
      name        = "http"
    }
    type = "ClusterIP"
  }
}

resource "kubernetes_deployment" "apicurio" {
  metadata {
    name      = "apicurio-registry"
    namespace = local.namespace
    labels = {
      app = "apicurio-registry"
    }
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "apicurio-registry"
      }
    }

    template {
      metadata {
        labels = {
          app = "apicurio-registry"
        }
      }

      spec {
        container {
          name  = "apicurio-registry"
          image = "quay.io/apicurio/apicurio-registry-kafkasql:2.6.13.Final"
          
          port {
            container_port = 8080
          }

          resources {
            requests = {
              cpu    = "100m"
              memory = "256Mi"
            }
            limits = {
              cpu    = "500m"
              memory = "512Mi"
            }
          }

          env {
            name  = "KAFKA_BOOTSTRAP_SERVERS"
            value = var.kafka_bootstrap_server
          }
          
          env {
            name  = "QUARKUS_PROFILE"
            value = "prod" 
          }
          
          liveness_probe {
            http_get {
              path = "/health/live"
              port = 8080
            }
            initial_delay_seconds = 15
            period_seconds        = 10
          }
          
          readiness_probe {
            http_get {
              path = "/health/ready"
              port = 8080
            }
            initial_delay_seconds = 15
            period_seconds        = 10
          }
        }
      }
    }
  }
}