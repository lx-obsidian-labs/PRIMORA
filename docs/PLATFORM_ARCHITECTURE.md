# PRIMORA Platform Architecture

**Status:** Proposed architecture, draft 0.1  
**Scope:** Hosted Studio, compilation jobs, tickets, load balancing, storage, indexing and caching

This is a target design. It does not claim these services are currently deployed.

## 1. Goals

- Keep the editor responsive while jobs run remotely.
- Isolate compilation and execution workloads.
- Provide durable job tickets and status retrieval.
- Scale workers independently from the API.
- Prevent noisy-neighbour resource exhaustion.
- Make projects and symbols searchable.
- Reuse valid parse/build results safely.
- Preserve tenant isolation and auditability.
- Keep a local-only Studio mode available.

## 2. Logical architecture

~~~text
Browser / Desktop Studio
          |
      API Gateway
          |
 Authentication / Authorization
          |
 Request validation + rate limits
          |
 Load balancer / job dispatcher
          |
      Durable job queue <----> Ticket database
          |
      Worker scheduler
       /    |     \
   Worker Worker Worker
       \    |     /
   Artifact and result storage
          |
    Status and event delivery
~~~

Supporting services: session store, project/symbol index, dependency index, cache, telemetry/audit and future secret-manager integration.

## 3. Job lifecycle

1. Client submits operation, project reference and immutable source revision.
2. API authenticates and authorises access.
3. API validates request size, language version and requested operation.
4. Platform creates a durable job record and opaque ticket.
5. Job enters a durable queue.
6. Scheduler selects a healthy, compatible worker with capacity.
7. Worker fetches an immutable source snapshot and verified dependencies.
8. Worker calculates cache key and checks eligible cache layers.
9. Worker parses, validates, compiles or interprets.
10. Worker stores bounded logs, diagnostics, artifacts and result metadata.
11. Job state is updated transactionally.
12. Client retrieves status or receives an event.
13. Retention policy expires temporary artifacts and old job data.

A worker must not trust client paths or artifact IDs without project authorisation.

## 4. Job tickets

A ticket is an opaque identifier for a durable job record. It is not an authentication credential.

Suggested fields:
- ticket ID;
- tenant, user and project IDs;
- immutable source revision or digest;
- operation: parse, check, compile, run or test;
- language and AST schema versions;
- job state;
- priority and quota class;
- queue and worker assignment;
- created, started, updated and completed times;
- cancellation state;
- result and artifact references;
- bounded diagnostic summary;
- retention deadline.

Suggested state machine:

~~~text
CREATED -> QUEUED -> DISPATCHED -> RUNNING -> SUCCEEDED
                                      |       -> FAILED
                                      |       -> CANCELLED
                                      |       -> TIMED_OUT
                                      |       -> RESOURCE_LIMIT
~~~

Transitions must be validated. Terminal states cannot return to running. Retries create linked attempts; they do not erase prior attempt history.

Ticket IDs should be unguessable, but possession of a ticket must not grant access. Every read or cancellation operation requires authentication and authorisation.

## 5. Load balancing and scheduling

A scheduler should consider:
- worker health and readiness;
- active job count and queue depth;
- CPU and memory pressure;
- runtime/toolchain compatibility;
- tenant quota and priority;
- estimated resource class;
- region where data residency matters.

Required controls:
- active health checks and passive failure detection;
- graceful worker draining;
- bounded queue length;
- per-user and per-tenant concurrency quotas;
- back-pressure when capacity is exhausted;
- deadlines and cancellation;
- bounded retry attempts;
- idempotent submission using client request IDs;
- dead-letter handling for repeatedly failing jobs.

Retries must be safe. A worker may crash after writing an artifact but before acknowledging completion. Use idempotent writes and durable state transitions. Compilation should be pure where possible; execution effects require explicit capabilities.

## 6. Worker isolation

Submitted source and dependencies are untrusted. Production controls should include:
- separate low-privilege execution identity;
- process/container/VM isolation appropriate to threat model;
- ephemeral workspace and restricted filesystem;
- network disabled by default;
- no inherited environment secrets;
- CPU, memory, process, file-size and wall-clock quotas;
- output and log byte limits;
- cancellation propagated to the process;
- clean workspace between tenants;
- patched base images and pinned toolchains;
- security monitoring and audit.

A browser Worker or language evaluator is not an OS sandbox. Untrusted remote execution requires independently reviewed isolation.

## 7. Storage domains

| Data | Suggested store | Reason |
|---|---|---|
| Users, projects, permissions, job records | PostgreSQL or equivalent relational DB | Transactions and durable records |
| Queue | Durable queue; optional Redis coordination | Reliable dispatch |
| Active sessions | Redis or managed session store | Expiry and low latency |
| Artifacts and project archives | Object storage | Large immutable blobs |
| Project and ticket metadata | Relational DB indexes initially | Avoid premature search infrastructure |
| Hot cache | Redis or equivalent | Low-latency derived data |
| Audit events | Append-oriented durable store | Traceability and retention |

Cache must never be the system of record for tickets, permissions or project ownership.

## 8. Indexing

Indexing makes information searchable; caching avoids recomputing or retrieving it.

Potential indexes:
- project and file index;
- symbol definitions and references;
- module/dependency graph;
- build and artifact metadata;
- job/ticket lookup;
- documentation/tutorial search.

Each derived index entry should include tenant/project scope, source revision or content digest, indexer version and update time. Indexes must be rebuildable from authoritative records.

Start with database indexes and deterministic metadata extraction. Introduce a dedicated search engine only when query volume, ranking needs or measured scale justify the operational burden.

## 9. Caching

Potential layers:
- token/lexer cache;
- parsed AST cache;
- semantic-analysis cache;
- dependency-resolution cache;
- compilation/build artifact cache;
- documentation/search response cache.

Runtime result caching is more restrictive: only pure deterministic programs with fully represented inputs and capabilities may be considered. Do not cache arbitrary execution results by default.

Build cache keys must include all semantically relevant inputs:
- canonical source or AST digest;
- language and AST schema versions;
- compiler/runtime build ID;
- target platform;
- dependency lockfile digest;
- build flags and configuration;
- relevant capability or feature configuration.

Isolation rules:
- namespace private data by tenant/project;
- never expose private artifacts through a shared cache;
- use content addressing for immutable artifacts;
- define TTL and eviction by cache class;
- invalidate dependency-sensitive entries when inputs change;
- use atomic writes and verify artifact digests;
- treat corruption as a miss;
- support cache bypass for diagnosis.

## 10. Sessions and authentication

Authentication sessions and compilation tickets are separate.

- Session credentials authenticate a user and must be protected as secrets.
- Job tickets identify work and still require authorisation.
- Do not put bearer credentials in URLs or logs.
- Use secure HttpOnly SameSite cookies where cookie sessions are chosen.
- Apply CSRF controls where required.
- Support expiry, logout, rotation and revocation.
- Store minimal session state.
- Keep secrets out of browser local storage where possible.

## 11. Reliability and observability

Measure request rate/errors, queue depth/wait, job duration, worker utilisation, cancellation and timeout rates, cache hit/miss/eviction, index lag, artifact failures and per-tenant quota use.

Propagate correlation IDs across API, queue and workers. Avoid recording source or secrets by default. Alert on stuck jobs, queue saturation, worker crash loops, index lag and elevated failures.

Set service-level objectives only after measuring representative workloads. Do not publish availability or latency promises without operational evidence.

## 12. Implementation sequence

1. Local job abstraction and ticket state machine.
2. Durable job records and status API.
3. One isolated worker process with resource limits.
4. Durable queue and bounded retries.
5. Worker health and capacity-aware dispatch.
6. Artifact storage and retention.
7. Project and ticket database indexes.
8. AST/build cache with deterministic keys.
9. Metrics, tracing and alerts.
10. Multi-tenant isolation and production security review.

Start with a modular monolith and one worker if current scale does not justify distributed services. Preserve interfaces so services can be separated later. Do not add Redis, a search cluster or a fleet of workers before measured need.
