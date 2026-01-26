# Redis In-Memory Database Module

This module manages the Redis deployment for in-memory data storage.

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
|------|---------|
| <a name="requirement_helm"></a> [helm](#requirement\_helm) | 3.1.0 |

## Providers

| Name | Version |
|------|---------|
| <a name="provider_helm"></a> [helm](#provider\_helm) | 3.1.0 |
| <a name="provider_kubernetes"></a> [kubernetes](#provider\_kubernetes) | n/a |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [helm_release.redis](https://registry.terraform.io/providers/hashicorp/helm/3.1.0/docs/resources/release) | resource |
| [kubernetes_namespace.redis-namespace](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/namespace) | resource |

## Inputs

No inputs.

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_redis_db"></a> [redis\_db](#output\_redis\_db) | The Redis database number. |
| <a name="output_redis_host"></a> [redis\_host](#output\_redis\_host) | The hostname of the Redis server. |
| <a name="output_redis_port"></a> [redis\_port](#output\_redis\_port) | The port number of the Redis server. |
<!-- END_TF_DOCS -->
