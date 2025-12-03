output "registry_url" {
  description = "The URL of the Apicurio Registry service."
  value = "http://apicurio-registry-service.${local.namespace}.svc.cluster.local:8080"
}