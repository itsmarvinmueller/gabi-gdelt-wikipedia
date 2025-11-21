# gabi-gdelt-wikipedia-local

> [!IMPORTANT]
> This version of the system needs to be run on a kubernetes cluster with admin priviliges. The simplest way is to create a local cluster. F.e you can use [minikube](https://minikube.sigs.k8s.io/docs/start/?arch=%2Fwindows%2Fx86-64%2Fstable%2F.exe+download).

## Useful Ressources
- [Wikimedia Stream Documentation](https://stream.wikimedia.org/?doc#/streams/get_v2_stream_recentchange)
- [Strimzi Kafka Operator GitHub](https://github.com/strimzi/strimzi-kafka-operator)
- [Kubeflow Spark Operator GitHub](https://github.com/kubeflow/spark-operator)

## Terraform Provider List
- [Kubernetes Provider](https://registry.terraform.io/providers/hashicorp/kubernetes/2.38.0)
- [Helm Provider](https://registry.terraform.io/providers/hashicorp/helm/3.1.1)
- [Kubectl Provider](https://registry.terraform.io/providers/gavinbunney/kubectl/1.19.0)

## Configuration 
For the configuration of the SSE Kafka Connector please refere to this repo: https://github.com/cjmatta/kafka-connect-sse.


## TODO
- Fix Monitoring Dashboards
- Create Schema Repo for Kafka Topic (optional)
- Clean Up

