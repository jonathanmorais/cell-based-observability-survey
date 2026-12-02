# Search strategy (v1.0, aligned with screening_protocol.md v1.0)

Period: 2016–2026. Language: English. Automated searches run 2026-11-27 (run 2). Run 1 (S1–S2 only) and run 0 (superseded broader S1) are archived in `archive/` and are NOT screening inputs.

## Concept blocks

- **MESH:** "service mesh", Istio, Envoy, Linkerd, sidecar, Cilium, "ambient mesh", proxyless
- **OBS:** observability, telemetry, monitoring, "distributed tracing", tracing, metrics, OpenTelemetry, "access log(s)", "service graph"
- **OBS_CORE:** observability, telemetry, monitoring, tracing, metrics, OpenTelemetry
- **CELL:** "cell-based", "cell based architecture", bulkhead, "fault isolation", "blast radius", "failure containment", "fault containment", "failure isolation", "fault domain", "shuffle sharding"
- **PROP:** "failure propagation", "fault propagation", "error propagation", "cascading failure(s)"
- **CARD:** cardinality, "high-cardinality", "time series database", "time-series database", columnar, OLAP
- **BIZ:** "data lake", lakehouse, "data warehouse", OLAP, "business observability", "business metrics", "business intelligence", chargeback, showback, FinOps
- **CLOUD:** microservice(s), "service mesh", Kubernetes, "cloud native", "cloud-native" (S3 adds Prometheus, OpenTelemetry; S5 adds Istio, Envoy)

| ID | Logic | Serves |
|---|---|---|
| S1 | MESH AND OBS | RQ1, RQ4 |
| S2 | CELL AND CLOUD | RQ2, RQ4 |
| S3 | CARD AND OBS_CORE AND (CLOUD + Prometheus, OpenTelemetry) | RQ3 |
| S4 | PROP AND CLOUD AND OBS_CORE | RQ2 |
| S5 | BIZ AND (observability, telemetry, tracing, "access log(s)", metrics) AND (CLOUD + Istio, Envoy) | RQ5 |

## Automated (done, run 2) — `database_exports/`

| Database | S1 | S2 | S3 | S4 | S5 |
|---|---|---|---|---|---|
| Semantic Scholar (bulk API) | 528 | 205 | 51 | 113 | 90 |
| arXiv (cs.*, abstract field) | 42 | 12 | 5 | 16 | 5 |
| OpenAlex | pending (needs API key: `OPENALEX_API_KEY=... python3 search/slr_search.py search/database_exports openalex`) | | | | |
| DBLP | not run (bot challenge; title-only) | | | | |

Exact strings and counts: `database_exports/search_log_arxiv_semanticscholar.md`. Script: `search/slr_search.py`.

## Manual exports (you) — save RIS/CSV/BibTeX into `database_exports/`, one file per database x query, e.g. `ieee_S3.ris`

**IEEE Xplore** (Command Search, All Metadata, years 2016–2026)
```
S1: (("service mesh" OR "Istio" OR "Envoy" OR "Linkerd" OR "sidecar" OR "Cilium" OR "ambient mesh" OR "proxyless") AND ("observability" OR "telemetry" OR "monitoring" OR "distributed tracing" OR "tracing" OR "metrics" OR "OpenTelemetry" OR "access log*" OR "service graph"))
S2: (("cell-based" OR "cell based architecture" OR "bulkhead" OR "fault isolation" OR "blast radius" OR "failure containment" OR "fault containment" OR "failure isolation" OR "fault domain" OR "shuffle sharding") AND ("microservice*" OR "service mesh" OR "kubernetes" OR "cloud native" OR "cloud-native"))
S3: (("cardinality" OR "high-cardinality" OR "time series database" OR "time-series database" OR "columnar" OR "OLAP") AND ("observability" OR "telemetry" OR "monitoring" OR "tracing" OR "metrics" OR "OpenTelemetry") AND ("microservice*" OR "service mesh" OR "kubernetes" OR "cloud native" OR "cloud-native" OR "Prometheus" OR "OpenTelemetry"))
S4: (("failure propagation" OR "fault propagation" OR "error propagation" OR "cascading failure*") AND ("microservice*" OR "service mesh" OR "kubernetes" OR "cloud native" OR "cloud-native") AND ("observability" OR "telemetry" OR "monitoring" OR "tracing" OR "metrics" OR "OpenTelemetry"))
S5: (("data lake" OR "lakehouse" OR "data warehouse" OR "OLAP" OR "business observability" OR "business metrics" OR "business intelligence" OR "chargeback" OR "showback" OR "FinOps") AND ("observability" OR "telemetry" OR "tracing" OR "access log*" OR "metrics") AND ("microservice*" OR "service mesh" OR "Istio" OR "Envoy" OR "kubernetes" OR "cloud native" OR "cloud-native"))
```

**ACM Digital Library** (Advanced search; wrap each query as `Abstract:(...)`, Publication date 2016–2026). Use the same boolean bodies as IEEE, without the quotes around single words:
```
S1: Abstract:(("service mesh" OR istio OR envoy OR linkerd OR sidecar OR cilium OR "ambient mesh" OR proxyless) AND (observability OR telemetry OR monitoring OR "distributed tracing" OR tracing OR metrics OR opentelemetry OR "access log*" OR "service graph"))
S2: Abstract:(("cell-based" OR "cell based architecture" OR bulkhead OR "fault isolation" OR "blast radius" OR "failure containment" OR "fault containment" OR "failure isolation" OR "fault domain" OR "shuffle sharding") AND (microservice* OR "service mesh" OR kubernetes OR "cloud native" OR "cloud-native"))
S3: Abstract:((cardinality OR "high-cardinality" OR "time series database" OR "time-series database" OR columnar OR olap) AND (observability OR telemetry OR monitoring OR tracing OR metrics OR opentelemetry) AND (microservice* OR "service mesh" OR kubernetes OR "cloud native" OR "cloud-native" OR prometheus OR opentelemetry))
S4: Abstract:(("failure propagation" OR "fault propagation" OR "error propagation" OR "cascading failure*") AND (microservice* OR "service mesh" OR kubernetes OR "cloud native" OR "cloud-native") AND (observability OR telemetry OR monitoring OR tracing OR metrics OR opentelemetry))
S5: Abstract:(("data lake" OR lakehouse OR "data warehouse" OR olap OR "business observability" OR "business metrics" OR "business intelligence" OR chargeback OR showback OR finops) AND (observability OR telemetry OR tracing OR "access log*" OR metrics) AND (microservice* OR "service mesh" OR istio OR envoy OR kubernetes OR "cloud native" OR "cloud-native"))
```

**Scopus** (Advanced). Wrap each body above as `TITLE-ABS-KEY(<body>) AND PUBYEAR > 2015 AND SUBJAREA(COMP)`, e.g.:
```
S3: TITLE-ABS-KEY((cardinality OR "high-cardinality" OR "time series database" OR "time-series database" OR columnar OR olap) AND (observability OR telemetry OR monitoring OR tracing OR metrics OR opentelemetry) AND (microservice* OR "service mesh" OR kubernetes OR "cloud native" OR "cloud-native" OR prometheus OR opentelemetry)) AND PUBYEAR > 2015 AND SUBJAREA(COMP)
```

Record the run date and hit count of each manual search (append to the search log) for the PRISMA identification box.

## Other methods

- Backward/forward snowballing (Wohlin) on the included studies and on the secondary studies set aside under E1 — reported in PRISMA "records identified from other methods".
- Grey literature (Istio/Envoy docs, AWS Well-Architected cell-based guidance, ClickHouse/OpenTelemetry blogs — the draft's [1]–[8]) is cited in Background/Discussion only and is not part of the synthesized corpus.

## Decision 2026-11-27 (review team)

IEEE Xplore, ACM Digital Library, Scopus and OpenAlex were **not executed**: the review proceeds with arXiv and Semantic Scholar (run 2) only. The manual strings above are kept for transparency and possible future updates. Report this as a limitation (Threats to Validity) and in the PRISMA identification box.
