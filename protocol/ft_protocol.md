# Screening protocol: full-text stage
Full-text version of title/abstract protocol v1.1 (confirmed by the review team (Jonathan) on 2026-11-27). Derived mechanically from it: same eligibility, strands and exclusion codes; the full-text-only criteria FT-a to FT-d, already part of v1.1, now apply. No new criteria. Source: draft paper "Network Observability for Cell-Based Architectures: Measuring Istio Traffic by Cell" (2026-11-26) and `search/SEARCH_STRATEGY.md`.

Review (software engineering systematic literature review, PRISMA 2020; Kitchenham–Charters guidelines; PICOC framing): "Network Observability, Isolation and Blast Radius in Service-Mesh Microservice Architectures: A Systematic Literature Review".

Question: How does the literature observe service-to-service network traffic in service-mesh-based microservice systems, how does it measure isolation, failure containment and blast radius, and how does it handle the cardinality of the resulting telemetry?

Research questions (for synthesis; screening uses the eligibility rules below):
- RQ1. Which signals, data sources (metrics, access logs, traces, eBPF), attribution units and tools does the literature use to observe inter-service traffic in service-mesh / sidecar-based systems?
- RQ2. How does the literature define and measure isolation, failure containment, failure propagation and blast radius in microservice / cloud-native systems (including cell-based and bulkhead architectures), and with which metrics and evaluation methods (e.g., fault injection)?
- RQ3. How does the literature treat telemetry cardinality, aggregation, sampling and storage back-ends (time-series vs. columnar/OLAP) for this telemetry?
- RQ4. Does any study treat an isolation unit (cell, partition, shard, tenant, fault domain) as a first-class telemetry dimension, or measure traffic or errors crossing such a boundary? (Gap confirmation for the "cell as a telemetry dimension" agenda.)
- RQ5. Which telemetry dimensions of these systems (e.g., source/destination service, namespace, tenant, cell, partition key, endpoint, response code, latency, bytes) does the literature report exporting to data lakes, lakehouses, data warehouses or analytical (OLAP) stores, and for which business or non-operational uses (e.g., usage and product analytics, customer-impact analysis, SLA reporting, billing, chargeback/showback, cost and capacity planning)?

## Eligibility (full protocol)
- Population / context: microservice, service-mesh, container-orchestrated (e.g., Kubernetes) or otherwise cloud-native distributed software systems.
- Concept: a study is in scope if at least one of the following strands is a central subject (not a passing mention):
  - S-OBS: observability, telemetry, monitoring or tracing of service-to-service traffic where a service mesh, sidecar/proxy data plane (Istio, Envoy, Linkerd, Cilium, ambient mesh, proxyless mesh) or inter-service network traffic is the instrument or the object of study.
  - S-ISO: isolation, fault/failure isolation or containment, failure/fault/error propagation, cascading failures, blast radius, bulkhead or cell-based architecture, fault domains or shuffle sharding in such systems.
  - S-CARD: cardinality, aggregation, sampling or storage back-ends of metrics/traces/logs for such systems, with or without a service mesh.
  - S-BIZ: export of such telemetry to data lakes, lakehouses, data warehouses or OLAP stores, or use of such telemetry for business, product, customer-impact, SLA, billing or cost analytics, with or without a service mesh.
- Comparator: none required.
- Outcomes: any description, mechanism, metric, measurement or evaluation relevant to RQ1–RQ5.
- Design: primary studies of any design (technique proposal, experiment, case study, benchmark, industrial experience report). Peer-reviewed papers and preprints (arXiv) are eligible; preprints are flagged for quality assessment.
- Period: published 2016–2026 (search date 2026-11-27). Language: English (flag only at this stage).
- FT-a: the study reports a concrete mechanism, metric, measurement or evaluation answering at least one RQ (RQ1-RQ5).
- FT-b: the full paper is in English.
- FT-c: it is not a shorter or superseded version of another included report.
- FT-d: it has at least 4 pages of content (excluding references).

## "Service-mesh / network observability" (interpret broadly at screening)
Counts: Istio/Envoy/Linkerd/Cilium telemetry, sidecar or proxy metrics, access logs or traces of inter-service calls, service dependency graphs built from mesh or network traffic, eBPF-based observability of inter-service traffic in Kubernetes, performance or overhead studies of mesh telemetry, any study whose method explicitly consumes service-mesh or sidecar telemetry as its data source for another purpose (root-cause analysis, anomaly detection, autoscaling, scheduling or placement, canary or traffic-management analysis, policy generation).
Does not count on its own: application-level logging or tracing with no network or mesh component; generic infrastructure (CPU, node) monitoring; a mesh used only for security (mTLS, authorization) or traffic routing whose telemetry is not used or studied.

## "Isolation / containment" (interpret broadly at screening)
Counts: fault or failure isolation, containment, cascading-failure prevention or analysis, failure propagation measurement, blast radius, bulkhead, cell-based architecture, fault domains, shuffle sharding, circuit breakers or retries studied for their containment effect, performance or noisy-neighbour isolation between tenants or services, chaos engineering / fault injection that evaluates containment.
Does not count on its own: hardware, OS-kernel, microcontroller or HPC fault isolation; "cell-based" in biology, materials, cellular networks (radio cells) or manufacturing; security-oriented containment (sandboxing, lateral-movement or breach blast radius) unless it is measured through service-to-service traffic telemetry.

## "Telemetry for analytics and business use" (interpret broadly at screening)
Counts: pipelines that export metrics, traces or access logs of microservice / mesh systems to a data lake, lakehouse, warehouse or OLAP store (e.g., ClickHouse, Druid, BigQuery, Parquet on object storage); telemetry used to derive business KPIs, product or usage analytics, customer- or tenant-level impact, SLA/SLO reporting to customers, billing, chargeback/showback or FinOps.
Does not count on its own: business process monitoring (BPM, process mining) with no microservice telemetry; data lakes for IoT, vehicle or sensor telemetry outside a cloud-native software system; generic big-data platforms unrelated to system telemetry.

## Decisions
- "include" (code INC): the report concerns a microservice / service-mesh / cloud-native system, at least one strand (S-OBS, S-ISO, S-CARD, S-BIZ) is a central subject, and FT-a to FT-d are met.
- "unclear" (code UNC): information needed to decide is missing from the report itself (awaiting classification by the review team); not for a report that clearly fails a criterion.
- "exclude": give ONE code, the first that clearly fails, checked in this order, with the page and section where the deciding fact appears:
  - E1 publication type: secondary studies (systematic reviews, mapping studies, surveys, tertiary studies), editorials, prefaces, proceedings front matter, keynotes, tutorials, posters or standalone abstracts, theses, books, patents, errata.
  - E2 off-domain: not computing at all.
  - E3 context: computing, but not a microservice, service-mesh, container-orchestrated or cloud-native distributed software system.
  - E4 concept: correct context, but none of S-OBS, S-ISO, S-CARD, S-BIZ is a central subject (observability/isolation only a generic benefit, security-only, etc.).
  - E5 no mechanism, metric, measurement or evaluation answering any RQ (FT-a).
  - E6 not in English (FT-b).
  - E7 shorter or superseded version of an included report (FT-c).
  - E8 under 4 pages of content (FT-d).
  - E9 other reason (explain).

## Principles
- Sensitive: when the report plausibly meets every criterion but a deciding detail is ambiguous, prefer "include" with the ambiguity noted; use "unclear" only when the information is missing.
- Decisive: exclude when a criterion clearly fails in the full text, citing page and section.
- Judge the full text only; no recalled knowledge of the paper. Judge content, not language. Use the publication type in the record header for E1, but a record typed JOUR or CONF that is clearly a survey or review is E1.
- Secondary studies excluded under E1 are kept aside for backward snowballing and the Background/related-work section; they are not synthesized.

## Amendment log
| Date | Change | Reason | Records to re-screen |
|------|--------|--------|----------------------|
| 2026-11-27 | Full-text version derived from TA protocol v1.1 | Full-text stage | 34 retrieved reports (106 TA includes; 227 TA unclear not sought by team decision, see review_decisions_log.md) |
