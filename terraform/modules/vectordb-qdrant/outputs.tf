output "qdrant_url" {
  value = "http://qdrant.${local.namespace}.svc.cluster.local:6333"
}