# Kafka Module

This module manages the Kafka cluster, Kafka Connect, and related components using Strimzi operator.

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_helm"></a> [helm](#requirement\_helm) | 3.1.0 |
| <a name="requirement_kubectl"></a> [kubectl](#requirement\_kubectl) | 1.19.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_helm"></a> [helm](#provider\_helm) | 3.1.0 |
| <a name="provider_kubectl"></a> [kubectl](#provider\_kubectl) | 1.19.0 |
| <a name="provider_kubernetes"></a> [kubernetes](#provider\_kubernetes) | n/a |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [helm_release.kafbat-ui](https://registry.terraform.io/providers/hashicorp/helm/3.1.0/docs/resources/release) | resource |
| [helm_release.strimzi-operator](https://registry.terraform.io/providers/hashicorp/helm/3.1.0/docs/resources/release) | resource |
| [kubectl_manifest.kafka-cluster](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.kafka-connect](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.kafka-connect-monitor](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.kafka-monitor](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.kafka-nodepool](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubernetes_config_map.kafka-connect-metrics](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.kafka-metrics](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_namespace.kafka-namespace](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/namespace) | resource |
| [kubernetes_secret.docker-registry](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/secret) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_registry_base_url"></a> [registry\_base\_url](#input\_registry\_base\_url) | The base URL for the GitLab instance. | `string` | n/a | yes |
| <a name="input_registry_token"></a> [registry\_token](#input\_registry\_token) | The token for the GitLab Docker registry. | `string` | n/a | yes |
| <a name="input_registry_username"></a> [registry\_username](#input\_registry\_username) | The username for the GitLab Docker registry. | `string` | n/a | yes |
| <a name="input_schema_registry_url"></a> [schema\_registry\_url](#input\_schema\_registry\_url) | The URL for the schema registry. | `string` | n/a | yes |
| <a name="input_sse_connect_image"></a> [sse\_connect\_image](#input\_sse\_connect\_image) | The image URL for the SSE Kafka Connect. | `string` | n/a | yes |

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_bootstrap_servers"></a> [bootstrap\_servers](#output\_bootstrap\_servers) | Internal Kafka Bootstrap Servers URL. |
| <a name="output_cluster_name"></a> [cluster\_name](#output\_cluster\_name) | The name of the created Kafka cluster. |
| <a name="output_connect_address"></a> [connect\_address](#output\_connect\_address) | Kafka Connect REST API address. |
| <a name="output_connect_name"></a> [connect\_name](#output\_connect\_name) | The name of the Kafka Connect instance. |
| <a name="output_namespace"></a> [namespace](#output\_namespace) | The name of the created Kafka namespace. |
<!-- END_TF_DOCS -->
