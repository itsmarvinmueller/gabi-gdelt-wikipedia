FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /build

RUN git clone https://github.com/cjmatta/kafka-connect-sse.git .

RUN mvn clean package -DskipTests

FROM quay.io/strimzi/kafka:0.48.0-kafka-4.1.0

USER root

RUN microdnf install -y unzip

RUN mkdir -p /opt/kafka/plugins/sse

COPY --from=builder /build/target/components/packages/cjmatta-kafka-connect-sse-*.zip /tmp/connector.zip

RUN unzip /tmp/connector.zip -d /opt/kafka/plugins/sse && \
    rm /tmp/connector.zip && \
    chmod -R 777 /opt/kafka/plugins/sse

USER 1001