# Architecture Brief

## Company / Project

- Name: Airbnb
- Core product or service: Homes (marketplace connecting hosts and guests for home stays); since May 2025 also Experiences and Services (multi-product).
- Why architecture matters for this product: Airbnb's flagship page (Homes PDP) fans out to 20–30+ downstream services per request, so architecture choices directly govern uptime, latency, and how fast new product lines (Experiences, Services) can be added without destabilizing the core booking flow.

## Sources

| Source | What it supports | Confidence |
|---|---|---|
| Airbnb Engineering Blog (Medium) | Tech stack, SOA v1/v2 evolution, reliability patterns, data governance | Known |
| InfoQ / QCon talks (Airbnb engineers) | Monolith-to-SOA migration history, service counts, engineering headcount, Data Aggregator / Service Blocks | Known |
| Airbnb official project pages (airbnb.io, airbnb.tech, nerds.airbnb.com) | Airflow origin & architecture, high-availability infrastructure | Known |
| GitHub (SpinalTap repository) | Existence of the Spinal Tap CDC service | Likely (current production status unconfirmed) |

## Inferred Tech Stack

- Frontend: ⚠️ **Not covered by research — flagging rather than guessing.** No source reviewed addressed mobile/web frontend frameworks.
- Backend: Java + Dropwizard (Jersey 2) + Thrift IDL microservices ("SOA v2"), fronted by a GraphQL-based Data Aggregator and facade-based "Service Blocks." (Known)
- Database / storage: Amazon S3 used for Flink stream state/checkpoints (Known). ⚠️ **Primary OLTP/system-of-record database and analytical warehouse are not confirmed** — two candidate claims (Hadoop/Hive/Spark stack; Presto-vs-commercial-warehouses) were explicitly refuted during verification and excluded. Flagging rather than guessing at the current storage layer.
- Infrastructure / cloud: Kubernetes (container orchestration), Amazon ECR (container registry), Zookeeper + ETCD (fault tolerance/coordination). (Known)
- Monitoring / analytics: ⚠️ **Not covered by research.** Reliability *mechanisms* (CoDel queueing, back-pressure, rate limiting, bulkhead isolation) are confirmed, but no source described a monitoring/observability or analytics tool stack (e.g., metrics/logging platform).
- AI or data components: ⚠️ **Not covered by research.** No AI/ML platform (e.g., Aerosolve or successor) appeared in the verified findings — flagging rather than assuming one exists in current form.

## Architecture Style

- Style: Service-Oriented Architecture, evolved in two stages — SOA v1 (2018, flat many-to-many service calls, 400+ services) → SOA v2 (GraphQL Data Aggregator + facade-based Service Blocks, adopted as service count passed ~500 and engineering headcount ~2,000).
- Confidence: High for the overall SOA v1→v2 narrative and current SOA v2 components; Medium for the older four-layer data/derived-data/middle-tier/presentation model (has a split verification vote and predates SOA v2).
- Evidence: Airbnb Engineering Blog ("Building Services at Airbnb" series); InfoQ/QCon talks by Airbnb engineers ("Airbnb at Scale," "How to Tame Your Service APIs").
- Important unknowns: ⚠️ No source reconciles whether the 2018 four-layer data-flow model still applies under SOA v2, or whether SOA v2 (Data Aggregator/Service Blocks) has been extended to cover the new Experiences and Services product lines.

## Data Flow

Confirmed for the most recent (2025) state only: product domains are governed by explicit rules — no hybrid data models (a domain is either fully product-specific or fully shared/global, never mixed), consistent ID-naming conventions (e.g., `id_experience`, `id_service`), and namespace separation between product-specific and global/shared tables. Cross-service reads are inferred to flow through the GraphQL Data Aggregator and Service Block facades rather than direct service-to-service calls, though this specific end-to-end path (user action → aggregator → service block → storage) is an inference bridging older and newer findings, not a verified diagram. ⚠️ How data reaches analytics/monitoring systems downstream is **not covered by research** — flagging rather than guessing.

## Non-Functional Priorities

| Concern | Evidence | PM implication |
|---|---|---|
| Reliability | CoDel adaptive queueing, client back-pressure signaling, per-client rate limiting, bulkhead thread-pool isolation — built to contain cascading failures across 20–30+ service fan-out per request | Treat every added service dependency on a high-traffic page as a reliability-budget cost, not a free feature add |
| Scalability | Growth from ~100 to 1,200+ engineers (2014–2019) and 400→500+ services (2018–2020); Kubernetes-based Flink for stream processing at scale | Expect dedicated "platform" investment (aggregation/facade layers) to compete with customer-facing roadmap items as scale increases |
| Performance | Migration of Flink off Hadoop YARN/Airflow onto Kubernetes specifically to fix job-start/failure-recovery latency; internationalization platform cited microsecond-latency translation (2020 snapshot) | Low-latency requirements can force infrastructure migrations, not just code optimization |
| Privacy / compliance | ⚠️ **Not covered by research** — no source addressed data privacy, regulatory, or compliance architecture | Flagging — do not assume a specific compliance posture without further research |
| Maintainability | Explicit motivation for monorail → standardized service platform (Thrift IDL) migration was maintainability; SOA v2 facades aim to reduce coupling | Standardization/facade layers are a deliberate trade against short-term development speed |

## Product Trade-Offs

- What this architecture enables: Independent evolution of Homes, Experiences, and Services under clear data-ownership boundaries; scaling to 500+ services and 1,000+ deploys/day.
- What this architecture makes harder: Cross-product data reuse (explicitly forbidden by the "no hybrid data models" rule); adding new service dependencies to high-traffic pages without a reliability cost.
- Where technical debt might appear: The unreconciled gap between the 2018 four-layer service model and the newer SOA v2 design; residual Ruby/monorail code, since Ruby remained first-class as late as 2019.
- How this affects analytics or AI readiness: ⚠️ **Not covered by research** — flagging rather than guessing.

## PM Questions for Engineering

1. What does Airbnb's current batch/warehouse compute stack actually look like? (Prior Hadoop/Hive/Presto claims were refuted, leaving no confirmed public picture.)
2. Has the GraphQL Data Aggregator / Service Blocks (SOA v2) model been extended to support the new Experiences and Services product lines, or do they run on separate infrastructure?
3. Is Spinal Tap (CDC) still in production, or has it been replaced? (Most recent public references predate the 2025 multi-product architecture.)

## Final Takeaway

Airbnb evolved from a single Rails monolith into a large, Java/Thrift-based service-oriented architecture (400–500+ services), and — as service count and dependency fan-out grew — layered a GraphQL Data Aggregator and facade-based "Service Blocks" on top to tame cross-service complexity (SOA v2). Reliability engineering (CoDel queueing, back-pressure, rate limiting, bulkheads) exists specifically because flagship pages depend on 20–30+ downstream services, making added dependencies a direct availability cost. The 2025 expansion into Experiences and Services introduced strict data-governance rules (no hybrid models, per-product namespaces) that PMs should treat as upfront planning constraints, not implementation details. Several areas — frontend stack, primary database/warehouse, monitoring/analytics tooling, AI/ML components, and privacy/compliance architecture — are not covered by the public sources reviewed and are flagged above rather than guessed at.
