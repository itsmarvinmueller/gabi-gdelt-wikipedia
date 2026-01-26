# Nealyzer Architecture: Liquid Architecture for Scalable Real-Time Data Processing

## Overview

Nealyzer based on the **liquid architecture** designed to process real-time data streams from GDELT events and Wikimedia changes at scale. The liquid architecture paradigm emphasizes fluid, adaptive component composition that can dynamically adjust to varying workloads, data volumes, and computational demands. This approach provides elasticity and resilience across the entire data pipeline.

## Liquid Architecture Principles

The Nealyzer system implements the following core liquid architecture principles:

### 1. **Fluid Component Topology**
Components are decoupled and communicate asynchronously through well-defined interfaces (Kafka topics). This enables any component to be added, removed, or scaled independently without affecting the overall system. New data processing jobs can be deployed without downtime.

### 2. **Elastic Resource Management**
All core components run on Kubernetes, enabling automatic horizontal scaling based on demand:
- **Kafka Cluster** scales brokers to handle message throughput
- **Spark Jobs** parallelize data processing across multiple worker nodes
- **Vector Database** dynamically allocates resources for embedding storage
- **Redis** provides in-memory caching with automatic replication

### 3. **Dynamic Data Flow**
Data flows through the system in a reactive manner:
- Source systems (Wikimedia SSE, GDELT API) push events to Kafka topics
- Multiple independent processors consume from these topics in parallel
- Results are aggregated in Redis and Qdrant for real-time queries
- No direct dependencies between processing stages prevent bottlenecks

### 4. **Polymorphic Workload Distribution**
Different types of data processing tasks are distributed across specialized components:
- **ETL Jobs** (Spark): Raw data transformation and enrichment
- **Aggregation Jobs** (Spark): Statistical analysis and metrics
- **Embedding Jobs** (Spark): Vector embeddings for semantic search
- **Real-time Cache** (Redis): Instant data availability for UI

### 5. **Observability & Resilience**
- **Monitoring Stack** (Prometheus/Grafana) provides real-time insights into system performance
- **Logging Stack** (Loki) centralizes logs for troubleshooting
- **Schema Registry** ensures data consistency across evolving pipelines
- **Circuit-breaker patterns** prevent cascade failures through graceful degradation

## System Architecture

### Data Flow

![Data Flow Diagramm](data-flow.svg)

### Core Processing Layers

#### Layer 1: Message Distribution (Kafka)
- **Strimzi Kafka Operator** manages the Kafka cluster on Kubernetes
- **Kafka Connect** bridges external sources with Kafka topics using SSE connector
- **Apicurio Schema Registry** enforces schema evolution and data quality
- **Kafbat UI** provides visualization and monitoring of topics and messages

#### Layer 2: Stream Processing (Apache Spark)
Multiple independent Spark jobs operate in parallel:

1. **ETL Jobs**
   - `wikimedia-etl-job`: Transforms raw Wikimedia events into structured records
   - Schemas are validated against Apicurio registry before processing
   - Output: Enriched, normalized data ready for analysis

2. **Statistical Analysis Jobs**
   - `mentions-stats-job`: Aggregates mention frequencies and trends
   - `matches-stats-job`: Correlates Wikimedia edits with GDELT events
   - `exports-stats-job`: Computes aggregate statistics for reporting

3. **Embedding Generation**
   - `embedder-job`: Converts text content into vector embeddings
   - Uses semantic models for similarity search capabilities
   - Integrates directly with Qdrant vector database

All Spark jobs run on **Kubeflow Spark Operator**, enabling:
- Kubernetes-native job scheduling
- Automatic resource allocation and scaling
- Pod monitoring and failure recovery

#### Layer 3: Data Storage & Caching

**Redis Cache**
- Real-time statistics and aggregated results
- High-speed reads for the UI layer

**Qdrant Vector Database**
- Stores vectorized representations of documents and events
- Enables semantic similarity search across the entire dataset

#### Layer 4: Application & Presentation

**UI Application** (Python-based client)
- Queries Redis for real-time statistics
- Displays trends, correlations, and insights
- Connects to Kubernetes via port forwarding

### Observability & Operations

#### Monitoring Stack (Prometheus/Grafana)
- **Prometheus**: Scrapes metrics from all components
- **Grafana**: Dashboards for Kafka, Spark, Strimzi, and custom metrics
- Pod monitors and service monitors track system health in real-time

#### Logging Stack (Loki/Grafana)
- Aggregates logs from all Kubernetes pods
- Enables searching and correlation of logs across components
- Essential for troubleshooting in distributed environment

#### Schema Management
- **Apicurio Registry** maintains versioned schemas for all Kafka topics
- Prevents data quality issues through schema validation
- Supports schema evolution without breaking consumers

## Deployment Architecture

![Terraform Architecture](terraform-architecture.svg)

### Terraform Dependencies

![Terraform Dependencies](terraform-dependencies.svg)

## Key Architectural Patterns

### Asynchronous Message Processing
- All component communication through Kafka topics
- No synchronous RPC calls prevent cascading failures
- Each component processes at its own pace

### Event-Driven Architecture
- Data sources emit events when changes occur
- Kafka acts as the event backbone
- Components react to specific event types

### Infrastructure as Code (IaC)
- **Terraform** manages all infrastructure
- **Kubernetes manifests** define pod specifications
- **Helm charts** configure complex services
- Reproducible, versioned deployments

## Scalability Characteristics

### Horizontal Scalability
- **Kafka**: Add brokers to increase throughput
- **Spark**: More executors for parallel processing
- **Redis**: Sentinel mode for read replicas
- **Qdrant**: Clustering for distributed vector search

### Vertical Scalability
- All components support resource limit increases
- Kubernetes automatically manages pod placement
- No single monolithic bottleneck

### Workload Isolation
- Different data processing types run on separate Spark jobs
- Independent failure domains prevent system-wide outages
- Can prioritize or deprioritize specific job types

## Resilience & Fault Tolerance

### Redundancy Patterns
- Kafka replication ensures no message loss
- Spark checkpointing enables job recovery
- Redis persistence prevents data loss
- Multi-zone Kubernetes deployments (when available)

### Graceful Degradation
- If Spark job fails, other jobs continue operating
- Redis cache provides stale data rather than failures
- UI remains partially functional with data loss

### Self-Healing
- Kubernetes automatically restarts failed pods
- Spark Operator reschedules failed tasks
- Monitoring alerts enable manual intervention if needed

## Conclusion

Nealyzer implements a modern liquid architecture that prioritizes flexibility, scalability, and resilience. By leveraging Kubernetes, Kafka, Spark, and a carefully chosen set of components, the system can adapt to varying workloads while maintaining data consistency and operational visibility. The event-driven, asynchronous design ensures that components remain loosely coupled, enabling independent evolution and scaling of different system parts.
