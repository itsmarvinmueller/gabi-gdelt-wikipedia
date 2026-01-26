# Wikimedia Source Module

This module manages the Wikimedia data source integration.

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_kubectl"></a> [kubectl](#requirement\_kubectl) | 1.19.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_kubectl"></a> [kubectl](#provider\_kubectl) | 1.19.0 |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [kubectl_manifest.wikimedia-connector](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.wikimedia-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.wikimedia-topic-raw](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_apicurio_registry_url"></a> [apicurio\_registry\_url](#input\_apicurio\_registry\_url) | The URL of the Apicurio Registry service. | `string` | n/a | yes |
| <a name="input_cluster_name"></a> [cluster\_name](#input\_cluster\_name) | The name of the Kafka cluster where the Wikimedia topic will be created. | `string` | n/a | yes |
| <a name="input_connect_name"></a> [connect\_name](#input\_connect\_name) | The name of the Kafka Connect cluster where the Wikimedia connector will be deployed. | `string` | n/a | yes |
| <a name="input_namespace"></a> [namespace](#input\_namespace) | The Kubernetes namespace where the Wikimedia kafka resources will be deployed. | `string` | n/a | yes |

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_topic_name"></a> [topic\_name](#output\_topic\_name) | The name of the Wikimedia recent changes Kafka topic. |
| <a name="output_topic_name_raw"></a> [topic\_name\_raw](#output\_topic\_name\_raw) | The name of the Wikimedia recent changes raw Kafka topic. |
<!-- END_TF_DOCS -->
