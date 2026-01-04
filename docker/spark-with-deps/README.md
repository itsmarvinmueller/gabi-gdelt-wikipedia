# Spark with Dependencies
This Docker image provides an Apache Spark environment pre-configured with additional dependencies for enhanced functionality. It is built on top of the official Spark Docker image and includes the necessary Java packages (`packages.txt`) and Python libraries (`requirements.txt`).

## Dockerfile Structure
The Dockerfile is structured as follows:
1. **Base Image**: It starts from the official Apache Spark image.
2. **Java Dependencies**: It installs additional Java dependencies specified in `packages.txt`. It uses `coursier` to fetch and install these packages and also include transitive dependencies that are needed. It uses `groupId:artifactId:version` as the structure for the packages in the `packages.txt` file.
3. **Python Dependencies**: It installs Python libraries listed in `requirements.txt`.

## Building and Deploying the Image
To build and deploy the Docker image push the dockerfile to the repository.