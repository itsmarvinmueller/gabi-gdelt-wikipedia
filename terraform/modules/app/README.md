# App Module

This module manages the application client deployment.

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
| [kubectl_manifest.app-client-deploy](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubernetes_config_map.app-client-code](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_namespace.app-namespace](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/namespace) | resource |
| [kubernetes_secret.docker-registry](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/secret) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_python_image"></a> [python\_image](#input\_python\_image) | The Docker image URL for the Python environment. | `string` | n/a | yes |
| <a name="input_redis_db"></a> [redis\_db](#input\_redis\_db) | The Redis database number. | `string` | n/a | yes |
| <a name="input_redis_host"></a> [redis\_host](#input\_redis\_host) | The hostname of the Redis server. | `string` | n/a | yes |
| <a name="input_redis_port"></a> [redis\_port](#input\_redis\_port) | The port number of the Redis server. | `string` | n/a | yes |
| <a name="input_registry_base_url"></a> [registry\_base\_url](#input\_registry\_base\_url) | The base URL for the GitLab instance. | `string` | n/a | yes |
| <a name="input_registry_token"></a> [registry\_token](#input\_registry\_token) | The token for the GitLab Docker registry. | `string` | n/a | yes |
| <a name="input_registry_username"></a> [registry\_username](#input\_registry\_username) | The username for the GitLab Docker registry. | `string` | n/a | yes |

## Outputs

No outputs.
<!-- END_TF_DOCS -->
