FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /build

RUN git clone https://github.com/cjmatta/kafka-connect-sse.git .

RUN mvn clean package -DskipTests

FROM quay.io/strimzi/kafka:0.48.0-kafka-4.1.0

USER root

RUN microdnf install -y unzip

RUN mkdir -p /opt/kafka/plugins/sse
RUN mkdir -p /opt/kafka/plugins/apicurio

COPY --from=builder /build/target/components/packages/cjmatta-kafka-connect-sse-*.zip /tmp/connector.zip

RUN unzip /tmp/connector.zip -d /opt/kafka/plugins/sse && \
    rm /tmp/connector.zip && \
    chmod -R 777 /opt/kafka/plugins/sse

RUN curl -L -o /tmp/apicurio.zip https://repo1.maven.org/maven2/io/apicurio/apicurio-registry-distro-connect-converter/2.5.1.Final/apicurio-registry-distro-connect-converter-2.5.1.Final.zip && \
    unzip /tmp/apicurio.zip -d /opt/kafka/plugins/apicurio && \
    rm /tmp/apicurio.zip

RUN chmod -R 777 /opt/kafka/plugins

USER 1001