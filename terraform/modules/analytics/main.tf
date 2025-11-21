resource "kubectl_manifest" "test-spark-job" {
    yaml_body = templatefile("${path.module}/manifests/test-spark-job.yaml", {
        namespace = var.namespace
    })
}