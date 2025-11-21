# Kafka Connector for SSE
This folder contains the necessary content to build the Server-Sent-Events (SSE) connector for kafka connect. The Dockerfile is a structured as a two stage operation:

1. Build the SSE connector from the git source.
2. Create the custom strimzi kafka image with the SSE connector.

To deploy the docker image to the GitLab repo you can just push the new Dockerfile.