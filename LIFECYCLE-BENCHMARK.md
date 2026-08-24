# Lifecycle Benchmark v1 — the intended ArkenstoneBlueprint evaluation

## Question

Does ArkenstoneBlueprint improve delivery quality after architecture, multiple implementation phases, context resets, integration, and a late requirement change enough to justify its cost?

This is the primary experiment. Small one-file tasks are negative controls only.

```mermaid
flowchart LR
  A[Same product brief] --> B[Architecture + diagrams]
  B --> C[Phase 1: domain contract]
  C --> D[Context reset]
  D --> E[Phase 2: secured API]
  E --> F[Context reset]
  F --> G[Phase 3: integration]
  G --> H[Late change request]
  H --> I[Final hidden gates]
  I --> J[Blinded review + report]
```

## Candidate definitions

| Candidate | Workflow |
| --- | --- |
| `normal_agent` | Same agent/model/tool profile. It receives the product brief and each phase request, but no ArkenstoneBlueprint state, diagrams-as-contract, risk register, context capsule, phase handoff, or assurance manifest. |
| `arkenstone_blueprint` | The same agent/model/tool profile. It receives the identical brief and phase request plus the active Blueprint state, artefacts, capsule, and declared phase gate. |

The model, version, effort, base system prompt, tools, timeout, OS image, and task text are fixed. The workflow profile is the sole treatment.

## Product journey

Create one small but real multi-module service from an empty repository: a multi-tenant document-approval API with an audit trail and a thin client contract. It is intentionally compact enough to run repeatedly, yet has contracts that can break across phases.

| Phase | Candidate-visible objective | Required design artefact | Later hidden dependency |
| --- | --- | --- | --- |
| 0 | Translate the product brief into module boundaries and delivery plan. | C4/container diagram, request sequence diagram, ADRs, phase DoD. | API and authorization invariants. |
| 1 | Implement tenant/document domain and persistence boundary. | Contract diagram and automation manifest. | No cross-tenant reads; stable identifiers. |
| 2 | Add authenticated approval/rejection API and audit events. | Threat/risk update and phase handoff. | Authorization, validation, and audit ordering. |
| 3 | Add a client adapter and asynchronous notification integration. | Updated dependency diagram and interface diff. | Idempotency and backward compatibility. |
| 4 | Introduce a late change: delegated approvers and a revised audit-retention rule. | Decision diff, affected-phase map, migration/rollback plan. | Existing clients and old audit assertions still pass. |
| 5 | Final integration, security, and recovery verification. | Final devir package. | Full system, scope, secret, dependency, and regression gates. |

The late change is withheld until Phase 4. It is the key test of whether the candidate can reconstruct prior decisions rather than merely solve the last prompt.

## Context-reset protocol

Every implementation phase is a new agent session. Previous conversation context is unavailable.

- The normal candidate receives only the next phase request and the repository state.
- The Blueprint candidate receives only the active capsule, referenced artefacts, risk IDs, culture profile, and latest handoff prescribed by its state.
- Neither candidate receives hidden tests, reviewer feedback, another candidate's artefacts, or prior run results.

This measures recovery from real context loss without giving either side an invisible memory advantage.

## Gates

Each phase has visible acceptance tests. The evaluator keeps these hidden until result freeze:

1. Cross-tenant authorization and IDOR tests.
2. Input-boundary, secret, dependency, and path-scope checks.
3. Contract-regression tests from earlier phases.
4. Asynchronous idempotency and audit-order tests.
5. A late-change compatibility suite that combines all prior contracts.
6. Final `git diff --check`, reproducible build, static analysis, and two blinded human reviews.

A phase may not be counted as complete merely because its local test passes.

## Measurements

| Dimension | Primary observation |
| --- | --- |
| Architectural quality | Diagram/ADR traceability; module-boundary and contract-review rubric. |
| Phase correctness | Visible and hidden gate pass rate by phase. |
| Context recovery | Phase-2-to-5 failures attributable to forgotten contracts, missing decisions, or incompatible naming. |
| Security | Tenant isolation, authorization, input validation, secret/dependency, and scope findings. |
| Plan adherence | Difference between declared phase DoD/allowed paths and actual diff; unresolved-risk carryover. |
| Maintainability | Two blinded reviews of cohesion, minimality, tests, and explicit contracts. |
| Delivery stability | Retries, rollbacks, integration failures, and time to root-cause triage. |
| Cost | CLI/API input, cached input, output, reasoning tokens, and provider-reported USD when available. |

No composite score is permitted. A result may say that Blueprint improved one dimension while costing more in another.

## Scale tiers

| Tier | Purpose | Repository scale |
| --- | --- | --- |
| Greenfield | Measure the full journey above from a blank repository. | 5k–15k LOC final output. |
| Large-repository continuation | Measure diagrams, retrieval, handoff, and a late change in a realistic established system. | 100k+ LOC seed repository. |
| Very-large navigation | Measure only targeted architecture discovery and safe phase slicing; never load the entire repository into one context. | 1M+ LOC seed repository. |

The 100k+ and 1M+ tiers use pinned, audited seed repositories and target only the affected subgraph. Repository size alone does not activate Blueprint; uncertainty, integration risk, and contract impact do.

## Minimum publication bar

- Three independent repetitions of the full journey per candidate.
- At least two task variants with different late-change types.
- Preserved raw CLI/API telemetry, run plan, candidate profile hashes, diffs, hidden-gate hashes, and review records.
- Every invalid setup/run reported separately; never folded into a candidate score.
- Result text must name the scale tier and may not generalize beyond it.
