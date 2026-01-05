locals {
    namespace = "schema-registry"
    registry_url = "http://apicurio-registry-service.${local.namespace}.svc.cluster.local:8080"
    wikimedia_schema_artifact_id = "wikimedia.recentchange-value"
    gdelt_export_schema_artifact_id = "gdelt.export-value"
    gdelt_mentions_schema_artifact_id = "gdelt.mentions-value"
    matches_schema_artifact_id = "data.matches-value"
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

resource "kubernetes_config_map" "wikimedia-schema" {
  metadata {
    name      = "wikimedia-avro-schema"
    namespace = local.namespace
  }

  data = {
    "wikimedia.avsc" = file("${path.module}/schemas/wikimedia-recentchange.avsc")
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_job" "register-wikimedia-schema" {
  metadata {
    name      = "wikimedia-schema-registrar-job"
    namespace = local.namespace
  }

  spec {
    template {
      metadata {}
      spec {
        restart_policy = "OnFailure"

        container {
          name  = "curl-client"
          image = "curlimages/curl"

          command = ["/bin/sh", "-c"]
          args = [
            "curl -v -X POST -H 'Content-Type: application/json' -H 'X-Registry-ArtifactId: ${local.wikimedia_schema_artifact_id}' -H 'X-Registry-ArtifactType: AVRO' --data @/data/wikimedia.avsc '${local.registry_url}/apis/registry/v2/groups/default/artifacts?ifExists=RETURN_OR_UPDATE'"
          ]

          volume_mount {
            name       = "schema-vol"
            mount_path = "/data"
          }
        }

        volume {
          name = "schema-vol"
          config_map {
            name = kubernetes_config_map.wikimedia-schema.metadata[0].name
          }
        }
      }
    }
    ttl_seconds_after_finished = 300
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_config_map" "gdelt-export-schema" {
  metadata {
    name      = "gdelt-export-avro-schema"
    namespace = local.namespace
  }

  data = {
    "gdelt-export.avsc" = file("${path.module}/schemas/gdelt-export.avsc")
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_job" "register-gdelt-export-schema" {
  metadata {
    name      = "gdelt-export-schema-registrar-job"
    namespace = local.namespace
  }

  spec {
    template {
      metadata {}
      spec {
        restart_policy = "OnFailure"

        container {
          name  = "curl-client"
          image = "curlimages/curl"

          command = ["/bin/sh", "-c"]
          args = [
            "curl -v -X POST -H 'Content-Type: application/json' -H 'X-Registry-ArtifactId: ${local.gdelt_export_schema_artifact_id}' -H 'X-Registry-ArtifactType: AVRO' --data @/data/gdelt-export.avsc '${local.registry_url}/apis/registry/v2/groups/default/artifacts?ifExists=RETURN_OR_UPDATE'"
          ]

          volume_mount {
            name       = "schema-vol"
            mount_path = "/data"
          }
        }

        volume {
          name = "schema-vol"
          config_map {
            name = kubernetes_config_map.gdelt-export-schema.metadata[0].name
          }
        }
      }
    }
    ttl_seconds_after_finished = 300
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_config_map" "gdelt-mentions-schema" {
  metadata {
    name      = "gdelt-mentions-avro-schema"
    namespace = local.namespace
  }

  data = {
    "gdelt-mentions.avsc" = file("${path.module}/schemas/gdelt-mentions.avsc")
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_job" "register-gdelt-mentions-schema" {
  metadata {
    name      = "gdelt-mentions-schema-registrar-job"
    namespace = local.namespace
  }

  spec {
    template {
      metadata {}
      spec {
        restart_policy = "OnFailure"

        container {
          name  = "curl-client"
          image = "curlimages/curl"

          command = ["/bin/sh", "-c"]
          args = [
            "curl -v -X POST -H 'Content-Type: application/json' -H 'X-Registry-ArtifactId: ${local.gdelt_mentions_schema_artifact_id}' -H 'X-Registry-ArtifactType: AVRO' --data @/data/gdelt-mentions.avsc '${local.registry_url}/apis/registry/v2/groups/default/artifacts?ifExists=RETURN_OR_UPDATE'"
          ]

          volume_mount {
            name       = "schema-vol"
            mount_path = "/data"
          }
        }

        volume {
          name = "schema-vol"
          config_map {
            name = kubernetes_config_map.gdelt-mentions-schema.metadata[0].name
          }
        }
      }
    }
    ttl_seconds_after_finished = 300
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_config_map" "matches-schema" {
  metadata {
    name      = "matches-avro-schema"
    namespace = local.namespace
  }

  data = {
    "matches.avsc" = file("${path.module}/schemas/matches.avsc")
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}

resource "kubernetes_job" "register-matches-schema" {
  metadata {
    name      = "matches-schema-registrar-job"
    namespace = local.namespace
  }

  spec {
    template {
      metadata {}
      spec {
        restart_policy = "OnFailure"

        container {
          name  = "curl-client"
          image = "curlimages/curl"

          command = ["/bin/sh", "-c"]
          args = [
            "curl -v -X POST -H 'Content-Type: application/json' -H 'X-Registry-ArtifactId: ${local.matches_schema_artifact_id}' -H 'X-Registry-ArtifactType: AVRO' --data @/data/matches.avsc '${local.registry_url}/apis/registry/v2/groups/default/artifacts?ifExists=RETURN_OR_UPDATE'"
          ]

          volume_mount {
            name       = "schema-vol"
            mount_path = "/data"
          }
        }

        volume {
          name = "schema-vol"
          config_map {
            name = kubernetes_config_map.matches-schema.metadata[0].name
          }
        }
      }
    }
    ttl_seconds_after_finished = 300
  }
  depends_on = [kubernetes_service.apicurio, kubernetes_deployment.apicurio]
}