# Components
This document provides an overview of the various components used in the project, including their purpose and how they interact with each other.

## Docker Images
The project utilizes several Docker images to encapsulate different functionalities. Each image is built from a specific Dockerfile located within the project structure. The following Docker images are used:
- **Kafka Connect for Server-Sent-Events Image**: Built from `docker/kafka-connect-sse/Dockerfile`, this image is used to facilitate the integration of Server-Sent-Events with Kafka.
- **Spark with Dependencies Image**: Built from `docker/spark-with-deps/Dockerfile`, this image provides a Spark environment pre-configured with necessary dependencies for data processing tasks.
- **Python with Dependencies Image**: Built from `docker/python-with-deps/Dockerfile`, this image offers a Python environment equipped with required libraries and tools for various data processing and analysis tasks.

## Terraform Modules
The project is structured using Terraform modules to promote reusability and modularity. Each module encapsulates specific functionality, making it easier to manage and update. The following Terraform modules are included in the project:
- **Monitoring Stack Module**: Located at `terraform/modules/monitoring-stack`, this module sets up a monitoring stack for the project, including dashboards and alerting mechanisms.
- **Spark Job Module**: Located at `terraform/modules/analytics`, this module manages the deployment and configuration of Spark jobs within the project.
- **App Module**: Located at `terraform/modules/app`, this module handles the deployment of the main application components.
- **Kafka Module**: Located at `terraform/modules/kafka`, this module manages the Kafka infrastructure required for the project.
- **Logging Stack Module**: Located at `terraform/modules/logging-stack`, this module sets up the logging infrastructure for the project, ensuring that logs are collected and stored appropriately.
- **Vector Database (Qdrant) Module**: Located at `terraform/modules/vectordb-qdrant`, this module manages the deployment and configuration of the vector database used for storing embedded data.
- **In-Memory Database (Redis) Module**: Located at `terraform/modules/inmemdb-redis`, this module handles the deployment and configuration of the Redis in-memory database for caching and fast data retrieval for the ui.
- **Schema Registry Module**: Located at `terraform/modules/schema-registry`, this module handles the deployment and configuration of the schema registry for managing data schemas within the project.
- **Spark Operator Module**: Located at `terraform/modules/spark`, this module manages the deployment of the Spark Operator for orchestrating Spark applications on Kubernetes.
- **Source GDELT Module**: Located at `terraform/modules/sources/gdelt`, this module is responsible for sourcing data from the GDELT project.
- **Source Wikipedia Module**: Located at `terraform/modules/sources/wikipedia`, this module handles the sourcing of data from Wikipedia.

Each module contains specific files and directories to support its functionality, such as `main.tf`, `variables.tf`, `outputs.tf`, and additional folders for scripts, manifests, or configuration files as needed.

## Documentation
Each Terraform module includes a `README.md` file that provides documentation specific to the module, including its purpose, inputs and outputs. This documentation is essential for understanding how to utilize each module effectively within the project. Additionally the `docs/` directory contains overarching documentation for the project, including architecture, conventions and best practices followed throughout the codebase.

## GitLab CI/CD
The project utilizes GitLab CI/CD for continuous integration and deployment. The `.gitlab/.gitlab-ci.yml` file defines the pipeline stages, jobs, variables, artifacts, and caching strategies to ensure efficient and reliable deployment processes. Each job is modular and focused on a single task, with clear documentation provided within the CI/CD configuration to facilitate understanding and collaboration among team members.