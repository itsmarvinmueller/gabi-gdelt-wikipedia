# Analytics Module

This module manages the analytics components including Spark jobs for data processing and statistics generation.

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
| [kubectl_manifest.embedder-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.exports-stats-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.kafka-to-redis-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.matches-stats-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.mentions-stats-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.spark-exports-stats-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.spark-matches-stats-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.spark-mentions-stats-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.spark-wikimedia-etl-job](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubectl_manifest.wiki-gdelt-matches-topic](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0/docs/resources/manifest) | resource |
| [kubernetes_config_map.embedder-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.kafka-to-redis-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.spark-exports-stats-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.spark-matches-stats-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.spark-mentions-stats-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_config_map.spark-wikimedia-etl-script](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/config_map) | resource |
| [kubernetes_secret.docker-registry](https://registry.terraform.io/providers/hashicorp/kubernetes/latest/docs/resources/secret) | resource |

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| <a name="input_cluster_name"></a> [cluster\_name](#input\_cluster\_name) | The name of the Kafka cluster where the matches topic will be created. | `string` | n/a | yes |
| <a name="input_gdelt_exports_topic"></a> [gdelt\_exports\_topic](#input\_gdelt\_exports\_topic) | The Kafka topic for gdelt exports. | `string` | n/a | yes |
| <a name="input_gdelt_mentions_topic"></a> [gdelt\_mentions\_topic](#input\_gdelt\_mentions\_topic) | The Kafka topic for gdelt mentions. | `string` | n/a | yes |
| <a name="input_kafka-topic-namespace"></a> [kafka-topic-namespace](#input\_kafka-topic-namespace) | The Kubernetes namespace for Kafka topics. | `string` | n/a | yes |
| <a name="input_kafka_bootstrap_server"></a> [kafka\_bootstrap\_server](#input\_kafka\_bootstrap\_server) | The Kafka bootstrap server address. | `string` | n/a | yes |
| <a name="input_namespace"></a> [namespace](#input\_namespace) | The Kubernetes namespace to deploy the analytics jobs into. | `string` | n/a | yes |
| <a name="input_qdrant_url"></a> [qdrant\_url](#input\_qdrant\_url) | The URL for the Qdrant vector database. | `string` | n/a | yes |
| <a name="input_redis_db"></a> [redis\_db](#input\_redis\_db) | The Redis database number. | `string` | n/a | yes |
| <a name="input_redis_host"></a> [redis\_host](#input\_redis\_host) | The hostname of the Redis server. | `string` | n/a | yes |
| <a name="input_redis_port"></a> [redis\_port](#input\_redis\_port) | The port number of the Redis server. | `string` | n/a | yes |
| <a name="input_registry_base_url"></a> [registry\_base\_url](#input\_registry\_base\_url) | The base URL for the GitLab instance. | `string` | n/a | yes |
| <a name="input_registry_token"></a> [registry\_token](#input\_registry\_token) | The token for the GitLab Docker registry. | `string` | n/a | yes |
| <a name="input_registry_username"></a> [registry\_username](#input\_registry\_username) | The username for the GitLab Docker registry. | `string` | n/a | yes |
| <a name="input_schema_registry_url"></a> [schema\_registry\_url](#input\_schema\_registry\_url) | The URL of the schema registry. | `string` | n/a | yes |
| <a name="input_spark_image"></a> [spark\_image](#input\_spark\_image) | The image URL for the Spark image. | `string` | n/a | yes |
| <a name="input_wikimedia_schema_artifact_id"></a> [wikimedia\_schema\_artifact\_id](#input\_wikimedia\_schema\_artifact\_id) | The schema artifact ID for Wikimedia data. | `string` | n/a | yes |
| <a name="input_wikimedia_topic_clean"></a> [wikimedia\_topic\_clean](#input\_wikimedia\_topic\_clean) | The Kafka topic for cleaned Wikimedia data. | `string` | n/a | yes |
| <a name="input_wikimedia_topic_raw"></a> [wikimedia\_topic\_raw](#input\_wikimedia\_topic\_raw) | The Kafka topic for raw Wikimedia data. | `string` | n/a | yes |

## Outputs

| Name | Description |
|------|-------------|
| <a name="output_exports_stats_topic"></a> [exports\_stats\_topic](#output\_exports\_stats\_topic) | The name of the exports stats topic. |
| <a name="output_matches_stats_topic"></a> [matches\_stats\_topic](#output\_matches\_stats\_topic) | The name of the matches stats topic. |
| <a name="output_mentions_stats_topic"></a> [mentions\_stats\_topic](#output\_mentions\_stats\_topic) | The name of the mentions stats topic. |
<!-- END_TF_DOCS -->
