# Conventions and Best Practices
This document outlines the conventions and best practices followed in this project to ensure code quality, maintainability, and collaboration efficiency.

## Terrraform Conventions
The project is structured using Terraform modules to promote reusability and modularity. Each module is designed to encapsulate specific functionality, making it easier to manage and update. For resource naming, we follow a dash-separated lowercase format (e.g., `resource-name`). Variables and outputs are clearly defined with descriptive names and types and use a underscore-separated lowercase format (e.g., `variable_name`). If a string is used in multiple places, it is defined as a local variable to avoid duplication and shared in the outputs (`outputs.tf`) if and only if needed.

### Module Structure
Each Terraform module contains the following files:
- `main.tf`: Contains the primary resource definitions.
- `variables.tf`: Defines the input variables for the module.
- `outputs.tf`: Specifies the outputs of the module.
- `versions.tf`: Specifies the required Terraform and provider versions (needed for non HashiCorp providers).
- `README.md`: Provides documentation specific to the module, including its purpose, inputs, outputs, and usage examples.

Each of those files has a specific purpose and is only included in the module if necessary. For example, if a module does not have any outputs, the `outputs.tf` file is omitted.

Some Terraform modules may also include additional files and folders such as:
- `files/`: A directory containing scripts or configuration files used by the module.
- `manifests/`: A directory for Kubernetes manifests if the module deploys Kubernetes resources.
- `values/`: A directory for Helm chart values files if the module deploys Helm charts.

For some modules, additional folders and files may be created as needed to support the module's functionality (e.g. `dashboards/` in the `monitoring-stack` module).

### Root Module
The root module, located at the project’s top level, orchestrates the deployment of all other modules. It includes a `main.tf` file that references the various modules and passes the necessary variables to them. The root module also contains a `variables.tf` file for global variables and an `outputs.tf` file for outputs that may be needed after deployment. A module block is created for each Terraform module used in the project, ensuring a clear and organized structure and should be structured as follows:

```hcl
module "module-name" {
  source = "./path/to/module"

  <input_variable_1> = var.input_variable_1
  <input_variable_2> = var.input_variable_2

  depends_on = [module.module-one, module.module-two]
}
```

The `depends_on` argument is only used when there is a direct dependency between modules that Terraform cannot automatically infer. It is important to avoid unnecessary dependencies to keep the deployment process efficient. The necessary providers are specified and configured in the `providers.tf` file of the root module.

### Variables as Input for Files
When using files (e.g., scripts, configuration files) within Terraform modules, it is essential to parameterize them using variables to enhance flexibility and reusability. The following conventions should be followed:
1. **Manifest Files**: For Kubernetes manifests or similar files, use placeholders for values that may change based on the environment or deployment context. These placeholders should be replaced with actual values using Terraform's `templatefile` function or similar mechanisms.
2. **Scripts**: For scripts (e.g., shell scripts, Python scripts), use environment variables or command-line arguments to pass in values. This allows the same script to be used in different contexts without modification.
3. **Configuration Files**: For configuration files (e.g., YAML, JSON), use placeholders or variables that can be substituted during the deployment process. This can be achieved using Terraform's `templatefile` function.
4. **Documentation**: Clearly document the expected variables and their purpose within the files themselves or in the module's `README.md` file. This helps users understand how to use the files effectively.

## GitLab CI/CD Conventions
The project utilizes GitLab CI/CD for continuous integration and deployment. The following conventions are followed in the `.gitlab/.gitlab-ci.yml` file:
1. **Stages**: Define clear stages for the CI/CD pipeline, such as `build`, `test`, and `deploy`.
2. **Jobs**: Each job should have a descriptive name and be associated with a specific stage. Jobs should be modular and focused on a single task.
3. **Variables**: Use GitLab CI/CD variables to manage sensitive information and configuration settings. Avoid hardcoding sensitive data in the `.gitlab/.gitlab-ci.yml` file.
4. **Artifacts**: Define artifacts for jobs that produce outputs needed by subsequent jobs. This ensures that necessary files are available throughout the pipeline.
5. **Caching**: Utilize caching to speed up the pipeline by reusing dependencies and build artifacts.

## Docker Conventions
Docker images are built using Dockerfiles located within `docker/` directory and only from these Dockerfiles. All the Docker images are included in the GitLab CI/CD pipeline and are stored in the GitLab Container Registry. The following conventions are followed:
1. **Multi-Stage Builds**: Use multi-stage builds to optimize the size of the final Docker image by separating the build environment from the runtime environment.
2. **Base Images**: Choose appropriate base images that are lightweight and secure. Use official images whenever possible.
3. **Layer Optimization**: Minimize the number of layers in the Docker image by combining related commands into a single `RUN` instruction.
4. **Environment Variables**: Use environment variables to configure the application within the Docker container. Avoid hardcoding configuration values in the Dockerfile.
5. **Documentation**: Include comments in the Dockerfile to explain the purpose of each instruction and any important considerations.