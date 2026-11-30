# Mizan logical architecture — v0.1
Status: G1 architectural review. The [L01 logical design](L01_LOGICAL_DESIGN.md) was approved on 29 November 2026 and the [L02 logical design](L02_LOGICAL_DESIGN.md) on 30 November 2026. Remaining component decomposition is proposed. Application implementation and physical deployment remain gated. Builds on [vision](VISION.md) and [architecture](ARCHITECTURE.md).

## Method
Apply TOGAF-inspired business, data, application and technology viewpoints; use C4-style context/container boundaries and focused logical component/sequence views. Logical capabilities are not microservices. The physical deployment and exact managed services remain undecided.

## Business architecture
Actors: enterprise sponsor (scope and funding), source-system owner (authorises connector access), domain owner (approves semantics and decisions), data steward (curates mappings), platform administrator (approves infrastructure change), business recipient (reviews findings), auditor (reads evidence), Mizan operator (runs and troubleshoots workflows). A person may assume several roles in a demo; approval authority remains explicit.

Value streams: onboard enterprise; publish governed data products; monitor cross-domain consistency; resolve and verify issues; measure and improve.

## Logical component responsibility model
| ID | Component | Owns | Input → output | Failure behaviour | Build/reuse hypothesis |
|---|---|---|---|---|---|
| L01 | [Enterprise Simulator](L01_LOGICAL_DESIGN.md) | Synthetic baseline, scenario variants and isolated truth | Blueprint, seed and clock → authorised source fixtures and separate evaluation truth | Block release and report baseline defects | Scenario orchestration and validation, with native Odoo Community 19 transactions |
| L02 | [Connector Framework](L02_LOGICAL_DESIGN.md) | Source registration, scoped access, observation, extraction, qualification, checkpoints and inventory | Approved scope → governed snapshots and versioned inventory with coverage | Retain prior checkpoint on persistence failure and expose unavailable or restricted coverage | Specialised Odoo and file adapters, with managed capabilities subject to G4 verification |
| L03 | Discovery Engine | Candidate entities, domains and mappings | Inventory → discovery report | Mark unresolved or low-confidence mappings | Build using metadata services |
| L04 | Enterprise Context Model | Approved organisation model, relationships and provenance | Reviewed discovery → versioned context model | Keep last approved version | Build logical model on governed storage |
| L05 | Governance Engine | Proposed policy, ownership and resource plan | Context model + existing policy → change plan | Block conflicts, escalate | Build planning; reuse governance enforcement |
| L06 | Provisioning Engine | Approved deployment and reconciliation | Approved plan → deployment receipt | Stop, report partial state, reconcile safely | Reuse infrastructure tooling |
| L07 | Data Product Engine | Transform, validate and publish data contracts | Snapshots + mappings → versioned products | Quarantine failed/late inputs; publish freshness status | Managed lakehouse/pipelines |
| L08 | Semantic Engine | Metric/entity definitions and comparability | Products + approved definitions → semantic contracts | Reject incomparable or ambiguous scope | Managed semantic capabilities + business mappings |
| L09 | Context Engine | Task-scoped authorised evidence assembly | Task + semantics + policies + memory → evidence bundle | Abstain on missing or unauthorised evidence | Retrieval services + custom composition |
| L10 | Consistency Engine | Detection, validation and explanation | Evidence bundle + rule → candidate findings | Abstain or request review; distinguish execution failure | Build domain logic; reuse compute/models |
| L11 | Agent Runtime | Bounded workflow execution and model/tool coordination | Task + allowed tools → typed result and trace | Bounded retries; fail closed on policy errors | Reuse orchestration/model infrastructure |
| L12 | Findings Registry | Issue identity, evidence, lifecycle and audit | Valid finding + observations → current state | Idempotent persistence; never resolve on missing data | Build lifecycle on managed storage |
| L13 | Organisational Memory | Approved scoped decisions and exceptions | Authorised decision → versioned record | Reject invalid scope or authority | Build domain logic |
| L14 | Notification Engine | Owner routing, preferences and delivery state | Finding + owner/prefs → delivery receipt | Retry or dead-letter; finding remains | Adapter + managed delivery |
| L15 | Evaluation Framework | Independent measurement and regression evidence | Isolated truth + results → metrics and reports | Mark incomplete evaluation, no claim | Reuse experiment tracking; build domain evals |
| L16 | Control and Observability | Cycle scheduling, correlated runs, health and cost signals | Schedule + run events → run status/metrics | Partial/failed cycle explicit | Reuse managed workflows and monitoring |
| L17 | Approval Workflow | Approval record, reviewer scope, version binding | Proposed change/decision + authorised review → approval record | Reject stale or unauthorised approvals | Reuse identity/workflow; build domain approvals |

## Responsibility boundaries
- L01 is synthetic test infrastructure. Only consumer-facing fixtures feed the authorised L02 reader. The isolated truth registry feeds independent L15 evaluation and has no runtime access path.
- L02 owns technical observations, qualification for intended use and coverage. L03 proposes interpretation, L05 consumes inventory for governance, and L04 retains approved business knowledge.
- L03 discovers candidates; L04 holds only approved model versions. It is not the task context assembler (L09).
- L05 proposes governance; L17 records approval; L06 applies approved changes. Neither agent nor detector can grant access. Platform-native enforcement remains authoritative.
- L07 owns dataset contracts and quality; L08 owns meaning and metric comparability; L09 owns retrieval and evidence selection.
- L10 determines whether evidence supports a contradiction; L11 executes bounded AI tasks, not business truth. L12 owns lifecycle, L13 owns approved decisions; L14 owns delivery only.
- L16 schedules/monitors; L15 independently evaluates. Truth fixtures never enter agent-accessible context.

## Logical information contracts
All contracts carry tenant, version, provenance and correlation IDs as applicable. Sensitive payloads use references and access checks.
| Artifact | Producer | Primary consumer | Minimum content |
|---|---|---|---|
| Versioned source inventory | L02 | L03/L05 | Observed structure, identifiers, declared relationships, scope, coverage, freshness, qualification and provenance |
| Governed source snapshot | L02 | L07 | Source values or references, schema, timestamps, completeness, scope and provenance |
| Discovery report | L03 | L04/L17 | Candidates, mapping confidence, unknowns, evidence |
| Enterprise model | L04 | L05/L08/L09 | Domain, hierarchy, entities, owners, relationships, approval version |
| Governance change plan | L05 | L17/L06 | Desired changes, existing-state diff, risk, dependencies |
| Approved plan / receipt | L17/L06 | L06/L07 | Version/hash, approver, scope, applied state, errors |
| Product contract | L07 | L08/L09 | Grain, schema, quality, freshness, lineage, access |
| Semantic definition | L08 | L09/L10 | Metric, version, currency, time, filters, recognition basis |
| Evidence bundle | L09 | L10/L11 | Authorised facts, policy passages, valid decisions, source refs, coverage |
| Finding observation | L10 | L12 | Rule/version, comparable scope, discrepancy, evidence, confidence |
| Finding state | L12 | L14/L15 | Stable issue ID, status, observations, audit timestamps |
| Approved decision | L13 | L09/L12 | Scope, approver, rationale, validity, evidence |
| Delivery receipt | L14 | L16 | Owner, channel, status, dedupe key; no unnecessary PII |
| Evaluation report | L15 | Operator | Dataset/model versions, counts, metrics, failures |

## Architectural gates
1. Agree components, terminology, authorities and artifact ownership.
2. Walk through order-to-cash and discount policy scenarios, including incomplete ingestion and legitimate differences.
3. Specify detailed information contracts and logical states; review governance boundaries.
4. Map capabilities to actual Databricks services and costs; choose physical deployment and environments.
5. Agree scoped ADRs, dependency-ordered work packages and acceptance criteria. Only then start code.

## Review decisions
Proposed: L17 and L16 are explicit additions to the earlier list to avoid hiding approval and operational responsibility. L01 is test infrastructure rather than a production dependency. No final service boundaries yet. Open: customer tenancy, identity, access to ERP, semantic authority, resource approval, persistence and orchestration choices.

## Workflow
Use current ChatGPT/Codex workspace for architectural discussion and Notion for transferable decisions. Local Markdown/Mermaid are versioned technical design artifacts. Move to VS Code/Codex for detailed schema contracts, validation, engineering and integration after review. Parallel agents should work against agreed contracts with non-overlapping work packages; use separate branches/worktrees for implementation.

Diagrams: [logical capabilities](diagrams/logical-components.mmd), [onboarding sequence](diagrams/onboarding-sequence.mmd), [consistency cycle](diagrams/consistency-sequence.mmd).

| Component | Specification and decisions | Editable diagrams |
| --- | --- | --- |
| L01 | [Approved design and proposed acceptance criteria](L01_LOGICAL_DESIGN.md), [ERP decisions](L01_ERP_FEASIBILITY.md) | [Logical flow](diagrams/l01-erp-reuse.mmd), [Fixture and evaluation flow](diagrams/synthetic-data.mmd) |
| L02 | [Approved design, alternatives and proposed acceptance criteria](L02_LOGICAL_DESIGN.md) | [Logical flow](diagrams/l02-connector-framework.mmd), [Extraction and recovery](diagrams/l02-extraction-sequence.mmd) |

Before advancing to L03, complete the [mandatory Lxx documentation stage-exit gate](AGENTS.md#mandatory-lxx-documentation-stage-exit-gate) and record verification in the [architecture roadmap](https://app.notion.com/p/426b71eeacba81d9865ef3729eff077b).

