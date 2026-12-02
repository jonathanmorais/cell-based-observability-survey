# Cell-Based Architectures and Their Observability: A Tutorial and Overview

*Draft v0.2, 2026-11-29. Internal draft; not submitted.*

**Abstract.** Cell-based architectures, also called cellular or bulkhead architectures, split a workload into independent copies called cells. Each cell serves a subset of customers or requests, and a thin router sends each request to its cell. The aim is to bound the impact of a failure, a bad deployment or an overload to a single cell. Large operators such as AWS, Slack, Roblox, GitLab, Salesforce and Okta have adopted the pattern, but it is described mostly in engineering blogs, design documents and provider guidance, and rarely in the academic literature. This paper is a tutorial and overview of cell-based architectures, written around one question: do cells really stay isolated, and how would we know? We first define what a cell is across industry implementations. We then examine whether and how cells communicate, through the router, shared services, replication, customer migration and gateways between cells. Next we catalogue the isolation mechanisms used at each layer: routing, network, compute, data, deployment, control plane and the observability plane itself. We then discuss where isolation breaks and what running many cells costs, and review how isolation is observed and verified today. The review draws on two sources. The first is a structured academic search: an earlier dual-reviewer screening of 975 records on mesh observability and isolation, plus a targeted search on cell architectures. The second is a set of engineering sources, each checked against its original page. We find that cells rarely achieve the full isolation the pattern promises. They interact through a small set of shared components, and isolation is verified mostly through planned experiments rather than continuous measurement. Standard telemetry is keyed by workload, not by cell. We close with a reference architecture for observability in cellular systems. Its principles are traced to the evidence: an observability stack local to each cell, a global view kept off the critical path, the cell as a first-class telemetry dimension, continuous measures of traffic leaking between cells, and storage chosen so that this dimension stays affordable.

**Keywords:** cell-based architecture, cellular architecture, bulkhead, blast radius, fault isolation, shuffle sharding, deployment stamps, static stability, service mesh, observability, telemetry cardinality

**Data and code:** the systematic-review data (search exports, screening logs, extraction) and the scripts that recompute every empirical number in this paper are openly available at https://github.com/jonathanmorais/cell-based-observability-survey

---

## Introduction

Modern online services are expected to stay available through hardware faults, network disruptions, bad deployments and overloads. A long line of engineering practice addresses this by limiting the *scope of impact* of a failure rather than trying to prevent every failure [@aws-cell; @aws-bulkhead]. The *cell-based architecture* is the most complete expression of this idea. A workload is divided into multiple isolated instances, called *cells*. Each cell is independent, shares no state with other cells and handles a subset of the overall requests [@aws-cell]. If a workload uses 10 cells to serve 100 requests and one cell fails, 90% of the requests are unaffected [@aws-cell].

The pattern is not new. Cell-like designs appeared during the service-oriented era at companies such as Tumblr, Flickr, Salesforce and Facebook, which used a self-contained unit to limit failures to a fraction of users [@infoq-dist]. What is new is its spread to cloud-native microservice platforms:
- Slack moved its most critical user-facing services to a cellular design over about 18 months, after partial outages caused by availability-zone network failures [@slack-cells].
- Roblox built cells inside its data centres as "blast walls" and served more than 70% of its back-end traffic from them [@roblox-cells].
- GitLab is building cells to scale GitLab.com horizontally [@gitlab-cells].
- AWS publishes guidance on the pattern [@aws-cell], and Microsoft documents the equivalent *Deployment Stamps* pattern [@azure-stamps].

Most of this knowledge lives in engineering blogs, design documents and provider guidance, not in peer-reviewed papers. Our targeted academic search (Section 1.3) found only a handful of papers whose subject is cell-based architecture as such. This leaves basic questions without a consolidated answer. What exactly is a cell? Do cells communicate, and if so how? How is isolation enforced, where does it break, and how would an operator know whether it holds? The last question matters most in practice. Isolation can erode silently as services, routes and shared dependencies are added. The tools that should reveal this erosion, such as service-mesh telemetry, report traffic by workload and namespace, not by cell [@istio-metrics].

This paper is a tutorial and overview for practitioners and researchers who design, run or study cellular systems. It is written in the style of a technical survey: it explains the building blocks, organises the evidence, and ends with a synthesis.

### Scope and Research Questions

The scope is cell-based architecture in general: cloud services, SaaS platforms and microservice systems, whether cells are accounts, regions, availability zones, clusters, namespaces or groups of machines. Six questions guide the overview:

- **RQ1. What is a cell?** Definitions, size and boundaries, the partition key, and the relationship to shards, bulkheads, shuffle sharding and deployment stamps.
- **RQ2. Do cells communicate? When, how and why?** Communication through the router, shared services, the control plane, data replication, customer migration and gateways between cells.
- **RQ3. How is isolation implemented?** Mechanisms at each layer: routing, network, compute, data, deployment, control plane and observability plane.
- **RQ4. Where does isolation break, and at what cost?** Shared dependencies, cross-cell calls, gray failures and the operational cost of running many cells.
- **RQ5. How is isolation observed and verified today?** Signals, blast-radius measures, chaos engineering and their gaps.
- **RQ6 (synthesis). Given the nature of cellularisation, what should an observability architecture look like?**

Out of scope are cells in other domains (radio cells, battery cells, biological cells), hardware-level fault isolation, and isolation for security alone (sandboxing, lateral movement).

### Contributions

1. A cross-industry definition of the cell and its relatives, with a comparison of how major operators draw cell boundaries (Table 1).
2. A taxonomy of interactions between cells, from the ideal of none to the shared components almost every real system keeps (Table 2).
3. A catalogue of isolation mechanisms by layer (Table 3), and of the ways isolation breaks and what it costs (Table 4), including the cost of observability itself.
4. A review of how isolation is observed and verified today, drawing on 23 primary studies from an earlier screening and on practitioner guidance (Table 5).
5. A reference observability architecture for cellular systems, with each principle traced to the evidence (Table 6, Fig. 1), and a set of open problems.

### Survey Methodology

The overview combines two academic searches with targeted engineering literature.

**Search 1: mesh observability and isolation (dual screening).** Five Boolean queries were run on 2026-11-27 against the arXiv API and the Semantic Scholar bulk-search API, for 2016–2026. They combined service mesh, cell/bulkhead/fault isolation, cardinality and storage, failure propagation, and business use of telemetry. After de-duplication, 975 records remained.
- Two independent, blinded reviewers screened titles and abstracts (Cohen's κ = 0.91). A third reviewer adjudicated conflicts, and a senior reviewer rechecked joint exclusions.
- Of 106 records rated clearly eligible, 34 open-access full texts were assessed (κ = 0.93), and 23 primary studies were retained and analysed with a fixed extraction form.
- The reviewers were large language models under human supervision. The review team set the criteria and approved each stage.

**Search 2: cell architectures (targeted).** On 2026-11-29, Semantic Scholar (three queries: cell-based or cellular architecture; shuffle sharding, blast radius or bulkhead; fault or failure isolation and domains combined with partition, shard, cell or tenant) and arXiv (two queries) were searched for 2010–2026.
- The searches returned 728 records. A keyword filter removed off-topic uses of "cell" (radio, battery, biological), leaving 226 records, 155 of them not seen in Search 1.
- The lead reviewer selected 12 on title and abstract. This single-reviewer step is less rigorous than Search 1.
- Two well-known systems papers, Physalia [@physalia] and Shard Manager [@shardmgr], were added from targeted web searches.

**Engineering literature.** Provider guidance (AWS, Microsoft Azure), design documents (GitLab), engineering blogs (Slack, Roblox, DoorDash, Meta, VTEX), architecture documentation (Salesforce, Okta, WSO2) and practitioner articles (InfoQ) were found by targeted web search. Each source was checked against its original page before citation. Three pages (DoorDash, the Salesforce architecture overview and the Okta whitepaper) could not be retrieved directly and were checked through search excerpts only; claims based on them are kept narrow.

**Limitations.** The search was targeted, not exhaustive. Engineering sources describe their own systems and are rarely independently verified. Several academic papers come from venues with weak review. Section 9 returns to these limits.

### Paper Organization

- Section 2: what a cell is (RQ1).
- Section 3: whether and how cells communicate (RQ2).
- Section 4: isolation mechanisms by layer (RQ3).
- Section 5: where isolation breaks and what it costs (RQ4).
- Section 6: how isolation is observed and verified (RQ5).
- Section 7: a reference observability architecture (RQ6).
- Section 8: related surveys.
- Section 9: conclusion and open problems.

## What Is a Cell? (RQ1)

### From Bulkheads to Cells

The cell takes its name from a ship's bulkheads, the vertical walls that split the hull into watertight compartments so that flooding in one does not sink the vessel [@aws-cell; @aws-bulkhead]. In software, the *bulkhead pattern* first meant separate resource pools, such as threads, connections or queues, per dependency or caller. A cell applies the same idea to the whole workload. AWS defines it as follows: a cell-based architecture "uses multiple isolated instances of a workload, where each instance is known as a cell. Each cell is independent, does not share state with other cells, and handles a subset of the overall workload requests" [@aws-cell].

### Anatomy: Router, Cells and Control Plane

AWS describes three components [@aws-cell]:
- **The cell router.** It is "the thinnest possible layer", responsible for routing requests to the right cell, "and only that". It presents a single endpoint to clients.
- **The cell.** It is "a complete workload, with everything needed to operate independently".
- **The control plane.** It handles administration: provisioning and de-provisioning cells and migrating customers between cells.

The router uses a *partition key*, such as a customer, account or resource ID. The key should "align with the grain of the service", meaning the natural way the workload can be divided with minimal cross-cell interaction [@aws-cell]. Choosing the key is the most consequential design decision. A key that matches the access pattern keeps almost all work inside one cell. A key that cuts across it forces cells to talk to each other (Section 3).

### Relatives: Shards, Stamps, Shuffle Shards and Zones

Several neighbouring ideas are often confused with cells:

- **Shards.** A shard partitions *data*, and the application serving it may still be shared. Meta's Shard Manager, for example, manages tens of millions of shards on hundreds of thousands of servers [@shardmgr-blog; @shardmgr]. A cell partitions the *entire stack*, including compute, data and dependencies.
- **Deployment stamps.** Microsoft's pattern deploys "multiple independent copies of application components, including data stores", where "each copy is called a stamp, or sometimes a service unit, scale unit, or cell". Each stamp serves a predefined set of tenants [@azure-stamps]. It is the same pattern under another name.
- **Shuffle sharding.** Each customer is assigned a pseudo-random combination of workers instead of one fixed cell. With eight workers and two per customer there are 28 possible shuffle shards, so the impact of a problem is 1/28 of customers [@shuffle].
- **Availability zones as cells.** Slack made each AWS availability zone a cell. Its design is built so that "failure of a system within one AZ is contained within that AZ" and traffic can be drained from an AZ at the frontend [@slack-cells].
- **Cells of cells.** Salesforce groups cells into *supercells*, which mark "a larger blast radius due to shared services across Cells" [@salesforce-hf]. WSO2's reference architecture uses "cell" for a group of related microservices behind a gateway, a different granularity closer to a bounded context [@wso2-cell].

### How Operators Draw Cell Boundaries

Table 1 compares cell definitions across the sources. Two axes stand out:

1. **Partition key or capacity unit.** Most designs partition by customer or tenant (AWS, Azure, GitLab, Okta). Slack and Roblox partition by *infrastructure*: an AZ or a group of machines, with services replicated across cells.
2. **Size.** Cells range from a Roblox cell of about 1,400 machines [@roblox-cells] to Physalia's tiny cells, each a small replicated Paxos group serving a few EBS volumes [@physalia].

Practitioner guidance favours fixed, predefined cell sizes. Smaller cells mean a smaller blast radius, while larger cells are easier to operate because there are fewer of them [@infoq-adopt]. Okta shapes its cells into a small number of predefined sizes and adds or splits cells to grow capacity [@okta-wp].

**Table 1.** How cells are defined across the reviewed sources.

| Source | Cell is… | Partition key | Size / count reported | Shared parts acknowledged |
|---|---|---|---|---|
| AWS guidance [@aws-cell] | Complete, independent workload copy | Customer or resource ID, aligned with the grain of the service | Example: 10 cells | Router, control plane |
| Azure Deployment Stamps [@azure-stamps] | Independent copy incl. data stores ("stamp") | Tenant | One or more stamps per region | Global traffic routing, shared services |
| Slack [@slack-cells] | An availability zone with siloed services | Infrastructure (AZ); users routed at edge | One cell per AZ | Strongly consistent datastores (Vitess) |
| Roblox [@roblox-cells] | A set of machines inside a data centre | Infrastructure; services striped across cells | ~1,400 machines per cell; ~30,000 machines in cells | Cross-cell communication of replicated services |
| GitLab [@gitlab-cells; @gitlab-topo] | Self-contained GitLab instance hosting many organisations | Organisation | Many cells plus a legacy cell | Topology Service, HTTP/SSH routers |
| Salesforce [@salesforce-hf] | A Salesforce instance; a scale unit and blast-radius boundary | Customer org | Grouped into supercells | Shared services per supercell |
| Okta [@okta-wp; @A-mukka] | Shared-nothing, identical replica of the whole service | Tenant | 9 production cells reported in 2021 | Consistency of operations across cells |
| Physalia (AWS EBS) [@physalia] | Small replicated key-value store (Paxos group) | Volume / client | Very many tiny cells | Placement on shared nodes, limited by design |
| WSO2 reference architecture [@wso2-cell] | Group of microservices behind a cell gateway | Functional domain | Not specified | Communication between cells via gateways |

## Do Cells Communicate? (RQ2)

### The Ideal: No Communication

In the ideal cell architecture, cells never call each other. The router sends each request to exactly one cell, and the cell serves it end to end. AWS frames the partition key as the way to minimise cross-cell interactions [@aws-cell], and practitioner guidance is direct: "Avoid chatty communication between cells. Limiting dependencies between cells will help them maintain fault isolation and avoid cascading failures" [@infoq-adopt]. WSO2 expresses the same goal as a cohesion rule: "the number of component-component connections within a cell should be higher than the number that crosses the cell boundary" [@wso2-cell].

### In Practice: Six Kinds of Cross-Cell Interaction

No system in our sources achieves zero interaction. The interactions fall into six kinds (Table 2).

1. **Routing and lookup.** Every request first meets the router, which must know which cell owns the key.
   - AWS keeps the router thin [@aws-cell].
   - At GitLab, the HTTP and SSH routers ask a central *Topology Service*, which holds the list of all cells, classifies requests, and monitors cell health from a watchdog and from failure rates reported by the routing service [@gitlab-topo].
   - Azure warns that "a centralized traffic routing service can be a complex component to design", and suggests deploying it in multiple regions and syncing the tenant-to-stamp mapping [@azure-stamps].
2. **Shared global services.** Some functions cannot be partitioned.
   - GitLab's Topology Service also leases non-overlapping ID ranges to each cell, so primary keys stay unique across the fleet [@gitlab-topo].
   - DoorDash reportedly deploys singleton services that have not moved to cells into one global cell [@doordash-zone].
   - Salesforce's supercells exist because of services shared across cells [@salesforce-hf].
3. **Replication across cells.** Infrastructure-partitioned designs replicate services across cells for redundancy.
   - Roblox replicates services both within and across cells, and notes that "we need to be thoughtful about how we manage cross-communication" [@roblox-cells].
   - Slack's stateful services needed replication across AZs, and its strongly consistent datastores made full siloing hard [@slack-cells].
4. **Customer migration.** The control plane moves customers between cells to rebalance load or split a cell [@aws-cell; @okta-wp].
   - GitLab moves all data of an organisation from one cell to another "without data loss", then switches the canonical cell in the Topology Service [@gitlab-cells].
   - Migration is one of the hardest parts of delivering a cell architecture [@infoq-dist].
5. **Cross-cell reads and aggregation.** Features that show data from all customers must gather it from many cells. The GitLab Topology Service "does not aggregate information from Cells", so such features must use other means to merge data from all cells [@gitlab-topo].
6. **Explicit APIs between cells.** In WSO2's model, cells consume each other's functions only through the APIs that their cell gateways expose. The gateway acts as "a policy enforcement point, an observability touchpoint, and an enabler for governance frameworks" [@wso2-cell].

**Table 2.** Taxonomy of interactions between cells.

| Kind | Direction | Why it exists | Isolation risk | Examples |
|---|---|---|---|---|
| Routing and lookup | Client → router → one cell | Map key to cell | Router or lookup store becomes a shared dependency | [@aws-cell; @gitlab-topo; @azure-stamps] |
| Shared global services | Cells → global service | Unique IDs, identity, singletons | Failure of the shared service hits all cells | [@gitlab-topo; @doordash-zone; @salesforce-hf] |
| Replication across cells | Cell ↔ cell | Redundancy, failover | Replication traffic couples cells; consistency stalls | [@roblox-cells; @slack-cells; @A-cosmos] |
| Customer migration | Cell → cell, via control plane | Rebalancing, splitting cells | Long-running, error-prone data moves | [@gitlab-cells; @okta-wp; @infoq-dist] |
| Cross-cell reads/aggregation | Global feature → many cells | Fleet-wide views | Fan-out load; queries depend on every cell | [@gitlab-topo; @gitlab-obs] |
| Explicit inter-cell APIs | Cell gateway ↔ cell gateway | Functional decomposition | Synchronous calls propagate failures | [@wso2-cell] |

## How Is Isolation Implemented? (RQ3)

Isolation must hold at every layer a request touches. Table 3 summarises the mechanisms by layer; the subsections give the details.

### Routing and Edge

Draining traffic at the edge is the main lever for containing a failure. Slack's design goal was to remove as much traffic as possible from an AZ within five minutes, without user-visible errors. When undraining, operators can send as little as 1% of traffic back to the AZ to test whether it has really recovered [@slack-cells]. Draining is a *generic* mitigation: as long as the failure is contained within one AZ, it works even before the root cause is understood [@slack-cells].

Router state needs care too. One practitioner design stores the cell mapping in an object store that the router reads, while a separate control plane manages its contents, so "the control plane can fail without affecting routing" [@infoq-adopt].

### Network

Within a cell, isolation means traffic stays inside it. Slack calls this *siloing*: a service is siloed if it "only receive[s] traffic from within their AZ and only send[s] traffic upstream to servers in their AZ". If no new user requests reach a siloed AZ, the services inside it quiesce on their own [@slack-cells]. DoorDash reportedly added zone-aware routing to its Envoy-based service mesh, which moved it toward AZ-based cells and cut data transfer across AZs [@doordash-zone; @infoq-dist]. In a service mesh, the same effect comes from locality-aware routing rules, but the standard mesh telemetry does not tell whether those rules hold (Section 6).

### Compute

Cells get their own compute. At Roblox a cell is a set of machines that must be "largely uniform" so that workloads can move between cells quickly. A cell can be deactivated and even fully reprovisioned from its definition in the source repository, with all of its ~1,400 machines rebuilt by automated tools [@roblox-cells]. On Kubernetes, cells are typically separate clusters or namespaces [@A-mohan], and on serverless platforms separate accounts or function groups per tenant [@A-kumar].

### Data

Data isolation is the hardest layer.
- **Separate data stores.** Azure stamps include their own data stores [@azure-stamps], and Okta's cells are shared-nothing down to the databases [@okta-wp].
- **Sharing inside the cell, not across cells.** Lal argues that microservices *within* one cell can share a database. This trades service-level independence for fewer data-integrity problems from distributed transactions, while keeping isolation between cells [@A-lal].
- **Keeping the database off the critical path.** Iqbal describes financial tax-calculation cells that use pre-computed state, so that a shared stateful dependency cannot propagate failures across the system [@A-iqbal].
- **Failing over at the partition level.** Azure Cosmos DB, at tens of millions of partitions, fails over geographically *per partition* rather than per region [@A-cosmos].

### Deployment

Bad changes are among the most common causes of outages, so cells double as deployment waves.
- Physalia assigns each cell exactly one deployment "colour", so a faulty rollout reaches only part of the fleet [@physalia].
- Roblox's deployment tool automatically "stripes" a service across cells, so service owners do not have to design replication themselves [@roblox-cells].

### Control Plane

AWS separates services into a control plane, which creates and changes resources, and a data plane, which provides the primary function. Data planes are "intentionally simpler", so "broad failure events are statistically less likely to occur in the data plane than the control plane" [@aws-fib]. *Static stability* takes this further: the data plane keeps working when the control plane is impaired. EC2 instances keep running even if new ones cannot be launched, and capacity is provisioned in advance in each zone instead of being launched after a failure [@aws-static].

The control plane can itself be divided into cells:
- Physalia came from the need to bound the blast radius of the EBS control plane [@physalia].
- Salesforce is sharding its service-mesh control plane so that a control-plane issue "only affects a subset of services rather than the entire mesh" [@sf-mesh].
- In wide-area networks, decentralising traffic-engineering controllers into slices limits a controller fault to its slice of the network [@A-devraj].

### Observability Plane

The observability stack is also a shared dependency, and so it needs isolation too.
- **VTEX.** For years VTEX used one centralised observability vendor. When that tool was unavailable or ingestion was delayed, the whole engineering team lost visibility. VTEX moved to metric collection split into shards by business division, each writing to its own managed Prometheus workspace, so that faults "occur locally and not globally" [@vtex-amp].
- **Salesforce Argus.** Salesforce's internal metrics platform ingests about 4 billion metrics per minute. For years it ran in a single AWS region, so one regional incident "could take down visibility globally". Full replication across regions was too expensive at that scale, so the team moved to a *geo-local* model: metrics are processed and stored close to their origin, and a federation layer routes queries to regional services using metadata on where each metric lives, avoiding a fan-out to every region [@sf-argus].
- **GitLab.** GitLab's cell design requires that "each cell has an entirely local observability stack that is independently accessible and operates independently", so that a cell can still be monitored "even if global or cell-local monitoring stack is struggling" [@gitlab-obs].

**Table 3.** Isolation mechanisms by layer.

| Layer | Mechanism | Examples |
|---|---|---|
| Routing / edge | Thin router; drain and undrain cells; router state that survives control-plane failure | [@aws-cell; @slack-cells; @infoq-adopt] |
| Network | Siloing (in-cell traffic only); zone-aware routing in the mesh | [@slack-cells; @doordash-zone] |
| Compute | Dedicated clusters, machine groups or accounts per cell; rebuild a cell from code | [@roblox-cells; @A-mohan; @A-kumar] |
| Data | Store per cell; sharing only inside a cell; pre-computed state; failover per partition | [@azure-stamps; @A-lal; @A-iqbal; @A-cosmos] |
| Deployment | Deployment colours per cell; striping services across cells | [@physalia; @roblox-cells] |
| Control plane | Separate control and data planes; static stability; cellular or sharded control planes | [@aws-fib; @aws-static; @physalia; @sf-mesh; @A-devraj] |
| Observability | Collection and storage per cell, shard or geography; stack local to each cell; federated global queries | [@vtex-amp; @sf-argus; @gitlab-obs] |

## Where Does Isolation Break, and at What Cost? (RQ4)

### Shared Components

Every interaction in Table 2 is a potential break in isolation.
- The router and lookup service are shared by design: every request depends on them. GitLab's design therefore treats its Topology Service as a critical component, targeting automatic failover with RTO and RPO under one minute for regional outages and 99.999% availability [@gitlab-topo].
- Shared stateful dependencies are the classic path for propagation. Iqbal notes that when such dependencies are shared, "a single bottleneck propagates failures outward until the entire execution path degrades" [@A-iqbal].
- Metadata, which governs partition assignment and service discovery, has been described as a more consequential failure domain than user data in large platforms [@A-jindal].

### Gray Failures and Imperfect Boundaries

Isolation fails in subtle ways when a cell is only partly sick. Slack's motivating incident was a *gray failure*: intermittent faults on a network link between AZs degraded service, while different components had different views of the system's availability [@slack-cells].

Cell placement creates its own trade-off [@infoq-adopt]:
- Cells that span several AZs are more resilient to the loss of a zone, but gray failures in one AZ are then hard to exclude from a given cell.
- Single-AZ cells make zone failures easy to act on, but recovering them may require replication that "may break the isolation properties of the cell design".

Slack acknowledges that some services cannot be siloed, and its strongly consistent datastores (Vitess) made the migration harder [@slack-cells]. Isolation is therefore partial by design.

### Independence Has a Coordination Cost

Fully independent cells can make decisions that conflict. In decentralised wide-area traffic engineering, autonomous slice controllers limit the blast radius of a controller fault. However, they can reach divergent traffic allocations that overload links by 30% beyond capacity [@A-devraj]. Isolation thus removes coordination, and with it some global guarantees.

### Propagation Through Calls

When cells do call each other, or call a shared service, the usual microservice propagation mechanisms apply. Retry amplification compounds across tiers [@R00809]. Retry storms and thundering herds create load peaks; fixed retries produced peaks of about 3.1× baseline, against about 1.4× with jittered exponential backoff, in one Kubernetes experiment [@R00681]. Slow dependencies exhaust callers' queues [@R00681]. Containment patterns are well known: timeouts, circuit breakers, bulkheads per dependency, retry budgets and backoff with jitter [@aws-retries; @R00842]. Their scope matters, though. A circuit breaker scoped per service rather than per endpoint can widen the impact of a single faulty endpoint [@R00705].

### The Cost of Many Cells

Cells multiply everything that used to exist once:
- **Infrastructure.** Single-tenant stamps need dedicated infrastructure [@azure-stamps].
- **Operational consistency.** Okta notes that keeping its many environments consistent is a challenge of the cell model [@okta-wp]. Roblox, as an always-on platform, could not move services during off-peak windows. It built its first cells from spare machines, then wiped and reprovisioned the machines it had migrated off to build more [@roblox-cells].
- **Automation.** AWS states that operating cells "requires a lot of automation and a set of very specific tools" [@aws-cell-obs].

Observability is a large part of this cost, and its history explains why the cell dimension is often missing:
- **Cardinality.** Time-series databases (TSDBs) charge, in money or memory, per distinct series. Each new label value multiplies series, and the Prometheus documentation warns against labels with unbounded values [@prom-naming].
- **Scale-out TSDBs.** Uber's M3 held more than 6.6 billion series [@m3]. Grafana Mimir needed about 7,000 CPU cores and 30 TiB of RAM in a test with 1 billion active series [@mimir].
- **Vendor pricing.** Vendors bill per series [@dd-custom], and Coinbase's Datadog bill was reported at $65M for 2021 [@coinbase]. VTEX cut its observability investment by about 41% after moving from a single vendor to sharded open-source collection on managed Prometheus [@vtex-amp].
- **Columnar stores.** Columnar analytical stores, which Cloudflare and Uber adopted for per-event data [@cloudflare; @uber-log], group data at query time, so their cost depends on rows and bytes rather than on label combinations [@ch-prom].

**Table 4.** Where isolation breaks, and what it costs.

| Break point | Mechanism | Consequence | Mitigation in sources | Sources |
|---|---|---|---|---|
| Router / lookup service | Shared by every request | Fleet-wide outage or misrouting | Thin router; router state independent of the control plane; multi-region router | [@aws-cell; @infoq-adopt; @gitlab-topo; @azure-stamps] |
| Shared global services | Non-partitionable functions | All cells affected | Global cell; supercells; high-availability deployment | [@doordash-zone; @salesforce-hf; @gitlab-topo] |
| Shared stateful dependencies | Bottleneck propagates failures | Whole execution path degrades | State per cell; pre-computed state | [@A-iqbal; @A-lal] |
| Gray failures | Partial, inconsistent faults | Hard to detect and exclude | Human-triggered drain; single-AZ cells | [@slack-cells; @infoq-adopt] |
| Independent decisions | No coordination between cells/controllers | Conflicting allocations, overload | Regularised objectives, randomised slicing | [@A-devraj] |
| Calls across cells | Retries, slow dependencies | Cascading failure | Backoff with jitter, breakers, budgets | [@R00809; @R00681; @aws-retries] |
| Central observability | Monitoring as shared dependency | Everyone blind during incidents | Stacks per shard, cell or geography | [@vtex-amp; @sf-argus; @gitlab-obs] |
| Many cells | Duplication of infrastructure and operations | Higher cost; drift between cells | Automation; fixed cell sizes; infrastructure as code | [@azure-stamps; @okta-wp; @roblox-cells; @infoq-adopt] |

## How Is Isolation Observed and Verified Today? (RQ5)

### Practitioner Guidance: Make Observability Cell-Aware

Provider guidance is clear about the goal but short on method. AWS states that "your entire observability stack needs to be cell-aware". It should be possible "to track each request and identify which cell it is destined for", giving operators "a new dimension to observe and react to" [@aws-cell-obs]. Practitioner guidance asks for aggregate and per-cell views of the number of cells, health, performance and cost. It notes that "additional tagging standards may be needed to get cell-level views" [@infoq-adopt]. GitLab's design adds a requirement for a unified global view across cells that "fans out to each cell, avoiding duplicate data storage", and routes alerts from cells to a global Alertmanager [@gitlab-obs].

### What Standard Telemetry Provides

In mesh-based systems, the data plane sees every request between services. Istio's standard metrics count requests, latency and bytes, keyed by source and destination workload, namespace, service and response code, with a `reporter` label telling which proxy reported [@istio-metrics]. There is no cell dimension. A cell identity exists only if it can be derived from existing labels, for example when each cell is a namespace. Otherwise it has to be added through the Telemetry API's `tagOverrides` [@istio-telapi-task; @istio-telapi-ref], at a cost in cardinality.

### What the Research Literature Measures

The 23 studies from Search 1 show how isolation is measured in research.
- **Blast radius has three operational definitions:**
  - the share of requests affected by an injected fault: 38% without containment against 1.2% with a full framework on a payment topology [@R00630];
  - graph reachability or an attenuated count of affected ancestors in the call graph [@R00006; @R00752];
  - load amplification from retries [@R00809].
- **Mesh telemetry is used for topology,** keyed by workload pair: call graphs from Istio byte counters [@R00021], and edge traffic combined with traces for scaling [@R00008].
- **Isolation is measured during experiments,** not continuously. Chaos engineering [@basiri] declares a blast radius for each experiment and aborts beyond it [@R00630]. The closest work to cell-level observation attributes sidecar telemetry to datacentres as failure domains during isolated deployments [@R00227].

None of the 23 studies attributes telemetry to cells keyed by partition, defines a cell-to-cell traffic matrix, or measures traffic leaking across a cell boundary in production. The evidence is also uneven. Of 17 fully analysed studies, five were rated high quality and six low quality; several report figures without a described experiment.

**Table 5.** How isolation is observed and verified, by approach.

| Approach | What it measures | When | Cell-aware? | Sources |
|---|---|---|---|---|
| Per-cell dashboards and tags | Health, performance and cost per cell | Continuous | Yes, if tagging standard exists | [@aws-cell-obs; @infoq-adopt] |
| Cell health in the routing plane | Watchdog, failure rates per cell | Continuous | Yes | [@gitlab-topo] |
| Drain / undrain experiments | Whether moving traffic away cures symptoms | During incidents | Yes (AZ cells) | [@slack-cells] |
| Chaos experiments with declared blast radius | Share of requests affected | Planned experiments | Partly | [@R00630; @basiri] |
| Graph reachability from traces | Endpoint availability under faults | Simulation / experiments | No (service level) | [@R00006; @R00752] |
| Mesh telemetry as topology | Workload-to-workload traffic | Continuous | No | [@R00021; @R00008; @istio-metrics] |
| Per-failure-domain sidecar telemetry | Blast radius and containment time per datacentre | During deployments | Datacentre, not cell | [@R00227] |

### Gaps

1. **G1. No continuous leakage measure.** No source measures, from production traffic, how much traffic or how many errors cross cell boundaries.
2. **G2. The cell is not a telemetry dimension by default.** It has to be added through tags or derived from existing labels, and guidance does not say how.
3. **G3. Global views risk becoming a shared dependency.** Only GitLab's design and Salesforce's Argus address this explicitly, with fan-out or federated queries instead of one central store [@gitlab-obs; @sf-argus].
4. **G4. Cost limits detail.** Cardinality pressure leads operators to drop the detailed dimensions needed to find *which* workload pair leaks (Section 5.5).

## A Reference Observability Architecture for Cellular Systems (RQ6)

The evidence in Sections 2–6 points to a set of design principles. Each is traced to the sources that motivate it (Table 6). Fig. 1 shows the resulting architecture. It is a synthesis, not an evaluated system: the individual elements exist in the sources, but no source describes them together.

### Principles

**O1. The observability plane is cellular too.** Each cell runs its own collection, storage and alerting, deployed and changed through the same process as the cell [@gitlab-obs]. A failure of monitoring in one cell must not blind the others, and a failure of the global stack must not blind any cell [@vtex-amp; @gitlab-obs].

**O2. The global view is off the critical path.** Fleet-wide views are built by fanning out queries to cells, or by asynchronous export, never by making cells depend synchronously on a central system [@gitlab-obs]. A federation layer that knows where each series lives can avoid querying every cell [@sf-argus]. Alerting may route upward to a global manager, but per-cell alerting keeps working without it [@gitlab-obs]. This applies static stability to observability: the per-cell "data plane" of telemetry keeps working when the global "control plane" of telemetry is impaired [@aws-static; @aws-fib].

**O3. The cell is a first-class dimension of every signal.** Every metric, log record and span carries the cell that produced it and, for traffic, the source and destination cell [@aws-cell-obs; @infoq-adopt]. The cheapest way is to make cell identity derivable from labels that already exist. In a Kubernetes mesh, one namespace per cell lets Istio's source and destination namespace labels carry it at no extra cardinality [@istio-metrics]. Otherwise, a cell label is added at the proxy with the Telemetry API [@istio-telapi-task].

**O4. Isolation is measured continuously, not only in experiments.** From the same telemetry, compute:
- a *cell traffic matrix* M, where M[i][j] is the request rate from cell i to cell j;
- a *leakage ratio* L = Σ_{i≠j} M[i][j] / Σ_{i,j} M[i][j];
- an *error leakage* indicator: the share of a cell's errors seen on calls that cross its boundary.

The expected value of L follows from Table 2. Routing, shared services and replication produce known, allow-listed edges. Any other edge between cells is a regression. Experiments then validate these measures instead of replacing them: drains [@slack-cells], chaos runs with a declared blast radius [@R00630], and reachability analysis [@R00006].

**O5. Shared components are observed as shared.** The router, lookup service, ID sequences and other global services [@gitlab-topo; @doordash-zone] get their own telemetry. Each call from a cell to them is labelled as such, so that a shared-dependency failure is recognisable as a fleet-wide event rather than many unrelated cell incidents.

**O6. Storage is chosen so that the cell dimension stays affordable.** Aggregated metrics keep the cell pair, which is small: about the number of cells when isolation holds. Per-request detail goes to a columnar store with retention limits, where cost depends on rows rather than series [@ch-prom; @ch-dash0; @otel-ch]. This lets a leak in M be traced back to the workload pair and endpoint that cause it, without making the TSDB carry that cardinality [@prom-naming; @mimir].

**O7. Cell health feeds the router and the control plane.** The router and control plane use per-cell health to stop routing to a sick cell, as GitLab's Topology Service does with watchdog and failure-rate signals [@gitlab-topo], and to support human drain decisions [@slack-cells]. Leakage measures extend this from "is the cell healthy" to "is the cell still isolated".

**O8. Telemetry also serves the business.** With the cell and partition key in telemetry, the same data can answer which customers an incident affected and support per-cell capacity planning and cost allocation [@aws-cell; @opencost; @lakehouse]. This is optional, and it requires the partition key to be propagated explicitly, for example as a header.

```mermaid
flowchart TB
  U[Clients] --> R[Cell router]
  R --> C1
  R --> C2
  subgraph C1[Cell 1]
    S1[Services + proxies] --> O1[Cell-local collector, TSDB, alerting]
    S1 --> P1[Per-request rows: columnar store]
  end
  subgraph C2[Cell 2]
    S2[Services + proxies] --> O2[Cell-local collector, TSDB, alerting]
    S2 --> P2[Per-request rows: columnar store]
  end
  S1 -. allow-listed .-> G[Shared services: lookup, IDs]
  S2 -. allow-listed .-> G
  O1 -. fan-out query / async export .-> GV[Global view: traffic matrix M, leakage L, fleet SLOs]
  O2 -. fan-out query / async export .-> GV
  GV -. health and leakage signals .-> CP[Control plane and router policy]
```

**Figure 1.** Reference observability architecture for cellular systems. Solid lines carry requests and telemetry inside a cell. Dashed lines are allow-listed or asynchronous interactions that must not create synchronous dependencies between cells.

**Table 6.** Principles of the reference architecture and the evidence behind them.

| Principle | Answers | Evidence |
|---|---|---|
| O1 Cellular observability plane | RQ3, RQ4 | Local stack per cell [@gitlab-obs]; sharded collection after vendor outages [@vtex-amp]; geo-local metrics [@sf-argus] |
| O2 Global view off the critical path | RQ2, RQ4 | Fan-out without duplicate storage [@gitlab-obs]; metadata-routed federation [@sf-argus]; static stability [@aws-static; @aws-fib] |
| O3 Cell as a first-class dimension | RQ5 | Cell-aware stack [@aws-cell-obs]; tagging standards [@infoq-adopt]; mesh labels lack cells [@istio-metrics] |
| O4 Continuous leakage measures | RQ2, RQ5 | Interaction taxonomy (Table 2); measures exist only in experiments [@R00630; @R00006; @R00809] |
| O5 Shared components observed as shared | RQ2, RQ4 | Topology Service shared by every request [@gitlab-topo]; global cells [@doordash-zone]; supercells [@salesforce-hf] |
| O6 Affordable storage of the cell dimension | RQ4 | Cardinality costs [@prom-naming; @mimir; @coinbase; @dd-custom]; columnar per-event stores [@cloudflare; @uber-log; @ch-prom] |
| O7 Health and leakage feed routing | RQ3 | Health-aware Topology Service [@gitlab-topo]; drains [@slack-cells] |
| O8 Business use (optional) | RQ1 | Partition key per customer [@aws-cell]; cost allocation [@opencost] |

### An Instantiation on Kubernetes and Istio

One way to realise the architecture, proposed here and not yet evaluated, is the following:
- each cell is a Kubernetes namespace, or a group of namespaces, with its own Prometheus-compatible collector and alerting (O1);
- a namespace-to-cell mapping turns Istio's `istio_requests_total`, filtered on one `reporter` to avoid double-counting, into the matrix M and the ratio L at query time (O3, O4) [@istio-metrics];
- Envoy access logs or spans are exported through the OpenTelemetry Collector to a columnar store with computed cell columns, so leaks can be traced to workload pairs (O6) [@istio-accesslog; @otel-ch];
- a global view queries the cells on demand (O2).

In Istio's ambient mode, L7 telemetry exists only at waypoint proxies, so attributing traffic to cells must be re-derived for that data path [@istio-ambient].

## Related Work

**Cell-based architecture.** No academic survey of cell-based architecture appeared in our searches. The closest systematic treatments are practitioner series [@infoq-dist; @infoq-adopt] and provider guidance [@aws-cell; @azure-stamps]. Academic papers address single aspects: cellular control planes [@physalia], shard management [@shardmgr], decentralised controllers [@A-devraj], partition-level failover [@A-cosmos], and data within cells [@A-lal; @A-iqbal].

**Resilience and failure diagnosis surveys.** Mohammad reviews recovery patterns for resilient microservices [@R00046]. Zhang surveys failure diagnosis in microservice systems [@R00063]. Sahebjade surveys root-cause analysis methods [@R00864]. Kalyankar surveys simulators of failure propagation [@R00713]. Opara reviews AI-driven chaos engineering [@R00727]. These focus on localising and recovering from faults, not on whether architectural boundaries contain them.

**Observability surveys.** Agarwal surveys observability in microservices [@R00271], and Saleh Sedghpour surveys service meshes and eBPF [@R00497]. Neither treats isolation units as telemetry dimensions.

**Positioning.** This overview is, to our knowledge, the first to join the definition, communication patterns and isolation mechanisms of cells with the question of how their isolation is observed. It closes with an observability architecture derived from that evidence.

## Conclusion and Open Problems

### Answers to the Research Questions

- **RQ1.** A cell is a complete, independent copy of a workload serving a subset of requests chosen by a partition key. Industry draws the boundary at very different levels, from an AZ or about 1,400 machines down to a small replicated store.
- **RQ2.** Cells do communicate. Even well-designed systems keep a router and lookup plane, shared global services, replication, customer migration and fleet-wide aggregation. The ideal is not zero interaction but a small, known and controlled set of interactions.
- **RQ3.** Isolation is implemented layer by layer: draining at the edge, siloed network paths, dedicated compute, data per cell, deployment waves, statically stable and cellular control planes, and observability stacks per cell.
- **RQ4.** Isolation breaks at shared components, under gray failures, through calls between cells, and wherever cells need coordination. Running many cells multiplies infrastructure, operational and observability cost.
- **RQ5.** Isolation is verified mostly through dashboards, drains and planned experiments. Telemetry is rarely cell-aware by default, and no source measures leakage between cells continuously in production.
- **RQ6.** Observability for cellular systems should itself be cellular. The global view stays off the critical path, the cell is a first-class dimension of every signal, leakage is measured continuously against an allow-list of interactions, shared components are observed as shared, and storage is chosen so that the cell dimension stays affordable.

### Open Problems

1. **P1. Leakage measures validated against failures.** Define, compute and validate M, L and error leakage on real or benchmark systems [@deathstar], comparing them with experimental blast-radius measures [@R00630; @R00006].
2. **P2. Cell attribution beyond namespaces.** Handle cells that span clusters, accounts or regions, traffic entering through ingress, and ambient meshes [@istio-ambient].
3. **P3. Cost of cell-aware telemetry.** Measure series growth, storage and query cost of cell labels in TSDBs against columnar per-request storage. To our knowledge, no such measurement exists for mesh telemetry [@ch-prom].
4. **P4. Observing gray failures per cell.** Detect partial, inconsistent failures that make drain decisions hard [@slack-cells].
5. **P5. Empirical evidence on cells.** Collect cross-company data on cell sizes, interaction types and incident containment. Today this knowledge is almost entirely self-reported by operators.

### Closing

Cell-based architecture promises that a failure in one cell stays in that cell. The sources show that the promise holds only partly. Cells keep a small set of shared components and interactions, and operators accept partial isolation where full isolation is impractical. That makes observing isolation essential, and today's tools are poorly suited to it: telemetry is keyed by workload, global monitoring is itself a shared dependency, and containment is measured only during experiments. Making observability cellular, with the cell as a first-class dimension and continuous measures of leakage, is the step that would let cellular systems verify the isolation they are built to provide.

## AI Use Disclosure

*[To be completed: LLM roles in screening, adjudication, extraction and drafting; models used; extent of human verification.]*

## References
