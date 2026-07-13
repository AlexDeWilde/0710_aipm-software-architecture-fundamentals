# Airbnb — Architecture Snapshot

## Company & Core Product
Airbnb — global marketplace connecting hosts and guests for home stays (Homes); since May 2025 also offers Experiences and Services.

## Sources Used
Airbnb Engineering Blog (Medium), InfoQ / QCon conference talks, Airbnb Tech (airbnb.tech), Airbnb.io open-source project pages, nerds.airbnb.com, GitHub (SpinalTap repository).

## Inferred Tech Stack (Latest)
Latest confirmed stack: Kubernetes-orchestrated Apache Flink for stream processing (migrated off Hadoop YARN/Airflow), Kafka as the primary event bus, Java/Dropwizard/Thrift-based microservices, a GraphQL Data Aggregator centralizing cross-service reads, and facade-based "Service Blocks" grouping services by business entity. Amazon S3 stores stream state/checkpoints; Zookeeper and ETCD provide fault tolerance; Amazon ECR hosts containers. Since the 2025 multi-product expansion, data governance now enforces per-product namespaces, non-hybrid data models, and consistent ID-naming conventions across Homes, Experiences, and Services domains. The legacy Rails monolith ("monorail") and Spinal Tap CDC status are unconfirmed for current state.

## Architecture Style & Confidence

| Aspect | Summary | Confidence |
|---|---|---|
| Overall style | Service-Oriented Architecture, "SOA v2": Java/Thrift microservices + GraphQL Data Aggregator + Service Block facades | High |
| Prior model (SOA v1, 2018) | Flat many-to-many service calls, 400+ services | High (historical) |
| Service scale | 500+ services, 2,000+ engineers (2020 snapshot) | High (dated) |
| Streaming layer | Kafka + Flink on Kubernetes | High |
| Data-flow layering (4-tier) | Data → derived-data → middle-tier → presentation services | Medium (2018-era, not reconciled with SOA v2) |
| Batch/warehouse layer | Hadoop/Hive/Presto claims | Low / Refuted — unconfirmed |

## Data Flow Hypothesis (Latest)
Most recent confirmed data-flow signal (2025): product domains route through per-product namespaces enforced by governance rules — no hybrid data models, consistent ID-naming (e.g., id_experience, id_service), and namespace separation between product-specific and global/shared tables. Cross-service reads are inferred to flow through the GraphQL Data Aggregator and Service Block facades (SOA v2), rather than direct service-to-service calls. How Kafka/Spinal Tap CDC integrates with this newer model is not confirmed publicly — this is an inference bridging the 2018 four-layer model and the 2025 governance principles, not a verified end-to-end diagram.

## Non-Functional Priorities
Reliability at scale is the dominant priority: CoDel adaptive queueing, client back-pressure signaling, rate limiting, and bulkhead isolation all exist specifically to prevent cascading failures across a 20–30+ service fan-out per request. Secondary priority: low-latency stream processing (motivated the Flink/Kubernetes migration away from batch-oriented Airflow scheduling). Global scale (multi-language, high request volume) is also a confirmed, longstanding priority via the internationalization platform.

## Product Trade-offs
Airbnb chose strict data-model separation ("no hybrid models") over shared/reusable schemas across Homes, Experiences, and Services — trading potential cross-product reuse and short-term convenience for long-term clarity, ownership boundaries, and reduced coupling risk as the company scales into a true multi-product platform.

## PM Role in This Environment
In this architecture, PMs act as boundary-setters as much as feature owners: scoping decisions (e.g., shared vs. product-specific data models, which services sit behind which facade) must be resolved before build, since Airbnb's own governance rules show hybrid approaches are costly to unwind later. PMs on high-traffic surfaces should also treat added service dependencies as a reliability-budget cost, not a free feature addition.

## Open Questions for Engineering
1. What does Airbnb's current batch/warehouse compute stack actually look like — prior Hadoop/Hive/Presto claims were refuted, leaving no confirmed public picture.
2. Has the GraphQL Data Aggregator / Service Blocks (SOA v2) model been extended to support the new Experiences and Services product lines, or do they run on separate infrastructure?
3. Is Spinal Tap (CDC) still in production, or has it been replaced — the most recent public references are several years old and predate the 2025 multi-product architecture.
