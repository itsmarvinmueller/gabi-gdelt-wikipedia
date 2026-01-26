# Nealyzer - Real-Time Data Processing System for Wikimedia Changes and GDELT Events

> [!IMPORTANT]
> This version of the system needs to be run on a Kubernetes cluster with admin priviliges. The simplest way is to create a local cluster. F.e you can use [minikube](https://minikube.sigs.k8s.io/docs/start/?arch=%2Fwindows%2Fx86-64%2Fstable%2F.exe+download).

## Project Overview
Nealyzer is a real-time data processing system designed to ingest, process, and analyze data from Wikimedia changes and GDELT events. The system leverages Apache Kafka for data streaming, Apache Spark for data processing, and Qdrant for vector similarity search. The architecture is deployed on a Kubernetes cluster using Terraform for infrastructure management.

### Analytical Research Question
How does the Wikipedia community react to globally reported events, and how do the tone and activity patterns differ by region and event type?

## Deployment
To start a minikube cluster with enough ressources use the following command:
```
minikube start --cpus 10 --memory 22000 --disk-size 40g --driver=hyperv
```
To stop the cluster use `minikube stop` and to destroy the cluster use `minikube destroy`.
This project uses Terraform to deploy the cluster ressources. First the providers and project need to be initilized via `terraform init`. After that you can use `terraform apply` to deploy the ressources. To destroy the ressources later on use `terraform delete`.

## Configuration 
For the configuration of the SSE Kafka Connector please refere to this repo: https://github.com/cjmatta/kafka-connect-sse.

### Terraform Variables
Create a new file (`terraform.tfvars`) in the top level terraform folder and create key-value-pairs for the following keys:
- `registry_base_url`: For this project the variable is set to the HAW Hamburg GitLab instance (`git.haw-hamburg.de`).
- `registry_username`: The username for the deploy token in the git repository (Repository Settings > Repository > Deploy Token) with at least `read_registry` permissions.
- `registry_token`: The value of the token that is generated in the creation of the token.
- `sse_connect_image`: URL for the sse-connect image stored in the GitLab registry.
- `spark_image`: URL for the spark image stored in the GitLab registry.
- `python_image`: URL for the python image stored in the GitLab registry.

## User Interfaces
To access the included user interface from the services we need port forwarding. The following list is a collection of the `kubectl` commands to port forward the intended service:
- **Kafbat**: `kubectl port-forward svc/kafbat-ui-kafka-ui 8080:80 -n kafka`
- **Grafana**: `kubectl port-forward svc/prometheus-stack-grafana 3000:80 -n monitoring`
- **Prometheus**: `kubectl port-forward svc/prometheus-stack-kube-prom-prometheus 9090:9090 -n monitoring`
- **Apicurio**: `kubectl port-forward svc/apicurio-registry-service 8081:8080 -n schema-registry`
- **Qdrant**: `kubectl port-forward svc/qdrant 6333:6333 -n qdrant`
- **Spark**: `kubectl port-forward pod/wikimedia-etl-job-driver 4040:4040 -n spark`

For the spark user interface it is important that in this case we port forward the driver pods (here f.e. the etl job for the wikimedia data). So the spark job needs to be running in order to view their user interface. 

To access the main user interface you need to get the current name of the app pod in Kubernetes. To do so enter `kubectl get pods -n app` and copy the app name then use the following command with the copied pod name to port forward the user interface: `kubectl port-forward pod/<POD-NAME> 5000:5000 -n app`. Now you can visit it [here](http://localhost:5000). 

## Limitations
- The current version of the system is only tested and verified to run on a local minikube cluster with the hyperv driver on Windows. Other environments might need additional configuration.
- The SSE Kafka Connector used in this project is not actively maintained. For production use cases it is recommended to use a different connector or implement a custom one.
- There is a race condition for the `wikimedia-etl-job` SparkApplication. If the schema that is created by the SSE Kafka Connector is not yet available in Apicurio when the Spark job starts, the job will fail. For future versions it would be better to eather explicitly add the schema to the schema registry in Terraform or implement other applicable workarounds.
- The spark jobs are currently using the schema registry via HTTP requests, which might not be optimal for production environments. In future versions you should use [ABRiS](https://github.com/AbsaOSS/ABRiS) or a similar library to integrate the schema registry with Spark that automatically handles schema retrieval and serialization/deserialization.
- The monitoring dashboards for Grafana are currently not working as intended. This needs to be fixed in future versions.
- The UI interface is a basic setup and should be further improved for better usability and user experience.

## Workaround for `java.io.FileNotFoundException` in Spark Operator
See [this](https://github.com/kubeflow/spark-operator/issues/1132#issuecomment-2688276488) workaround from a pull request in the official spark operator repository for the error `java.io.FileNotFoundException` when working with dependencys in `SparkApplications`.

## Useful Ressources
- [Wikimedia Stream Documentation](https://stream.wikimedia.org/?doc#/streams/get_v2_stream_recentchange)
- [GDELT Homepage](https://www.gdeltproject.org/)
- [Strimzi Kafka Operator GitHub](https://github.com/strimzi/strimzi-kafka-operator)
- [Kubeflow Spark Operator GitHub](https://github.com/kubeflow/spark-operator)

## Terraform Provider List
- [Kubernetes Provider](https://registry.terraform.io/providers/hashicorp/kubernetes/2.38.0)
- [Helm Provider](https://registry.terraform.io/providers/hashicorp/helm/3.1.1)
- [Kubectl Provider](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0)

## AI Declaration
This project uses Google Gemini 3 and/or other ai models for code generation and documentation assistance.
