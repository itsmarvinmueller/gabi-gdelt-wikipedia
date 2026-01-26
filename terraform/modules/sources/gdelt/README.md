# GDELT Source Module

This module manages the GDELT data source integration.

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_kubectl"></a> [kubectl](#requirement\_kubectl) | 1.19.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_kubectl"></a> [kubectl](#provider\_kubectl) | 1.19.0 |
| <a name="provider_kubernetes"></a> [kubernetes](#provider\_kubernetes) | n/a |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [kubectl_manifest.gdelt-export-deployment](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.gdelt-export-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.gdelt-mentions-deployment](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.gdelt-mentions-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubernetes_config_map.gdelt-scripts](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_apicurio_registry_url"></a> [apicurio\_registry\_url](#input\_apicurio\_registry\_url) | URL for the Apicurio schema registry. | `string` | n/a | yes |
| <a name="input_cluster_name"></a> [cluster\_name](#input\_cluster\_name) | The name of the Kafka cluster where the Wikimedia topic will be created. | `string` | n/a | yes |
| <a name="input_export_schema_artifact_id"></a> [export\_schema\_artifact\_id](#input\_export\_schema\_artifact\_id) | Schema artifact ID for GDELT export. | `string` | n/a | yes |
| <a name="input_kafka_bootstrap_servers"></a> [kafka\_bootstrap\_servers](#input\_kafka\_bootstrap\_servers) | Kafka bootstrap servers for the GDELT ingestion. | `string` | n/a | yes |
| <a name="input_mentions_schema_artifact_id"></a> [mentions\_schema\_artifact\_id](#input\_mentions\_schema\_artifact\_id) | Schema artifact ID for GDELT mentions. | `string` | n/a | yes |
| <a name="input_namespace"></a> [namespace](#input\_namespace) | The Kubernetes namespace where the Wikimedia kafka resources will be deployed. | `string` | n/a | yes |

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_export_topic_name"></a> [export\_topic\_name](#output\_export\_topic\_name) | The name of the Kafka topic for GDELT Export data |
| <a name="output_mentions_topic_name"></a> [mentions\_topic\_name](#output\_mentions\_topic\_name) | The name of the Kafka topic for GDELT Mentions data |
<!-- END_TF_DOCS -->
