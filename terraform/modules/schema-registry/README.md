# Schema Registry Module

This module manages the schema registry for Kafka message schemas.

<!-- BEGIN_TF_DOCS -->
## Requirements

No requirements.

## Providers

| Name | Version |
|------|---------|
| <a name="provider_kubernetes"></a> [kubernetes](#provider\_kubernetes) | n/a |

## Modules

No modules.

## Resources

| Name | Type |
|------|------|
| [kubernetes_config_map.gdelt-export-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.gdelt-mentions-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.matches-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.wikimedia-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_deployment.apicurio](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/deployment) | resource |
| [kubernetes_job.register-gdelt-export-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/job) | resource |
| [kubernetes_job.register-gdelt-mentions-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/job) | resource |
| [kubernetes_job.register-matches-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/job) | resource |
| [kubernetes_job.register-wikimedia-schema](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/job) | resource |
| [kubernetes_namespace.schema-registry-namespace](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/namespace) | resource |
| [kubernetes_service.apicurio](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/service) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_kafka_bootstrap_server"></a> [kafka\_bootstrap\_server](#input\_kafka\_bootstrap\_server) | The bootstrap server address for Kafka. | `string` | n/a | yes |

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_gdelt_export_schema_artifact_id"></a> [gdelt\_export\_schema\_artifact\_id](#output\_gdelt\_export\_schema\_artifact\_id) | The schema artifact ID for GDELT export data. |
| <a name="output_gdelt_mentions_schema_artifact_id"></a> [gdelt\_mentions\_schema\_artifact\_id](#output\_gdelt\_mentions\_schema\_artifact\_id) | The schema artifact ID for GDELT mentions data. |
| <a name="output_registry_url"></a> [registry\_url](#output\_registry\_url) | The URL of the Apicurio Registry service. |
| <a name="output_wikimedia_schema_artifact_id"></a> [wikimedia\_schema\_artifact\_id](#output\_wikimedia\_schema\_artifact\_id) | The schema artifact ID for Wikimedia data. |
<!-- END_TF_DOCS -->
