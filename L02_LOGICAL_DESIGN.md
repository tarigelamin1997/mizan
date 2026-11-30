# L02 Connector Framework

All eight logical responsibilities were approved by 30 November 2026. L02 is a product capability with an independent lifecycle from the L01 Enterprise Simulator. Physical design, Databricks service selection and measured acceptance remain pending. [Approved Notion design](https://app.notion.com/p/426b71eeacba810ea445f359d17d1d42)

## Scope and contracts

P0 covers the Odoo API and independent files in CSV/XLSX, PDF/Markdown and JSON/YAML. Register sources and authorise scope explicitly, then observe and extract automatically within that scope. Source controls remain authoritative. Dedicated integration identities are separate from L01's synthetic writer and from Mizan agents. Agents consume governed information or use explicitly authorised tools. L02 has read-only source access and no path to the isolated L01 ground truth.

The standardised output carries source and dataset identity, timestamps, observed structure, retrieved content or references, completeness and status, provenance and capability declarations. Governed persistence preserves source values. The versioned inventory exposes observations and coverage to L03 Discovery and L05 Governance. L03 proposes interpretations, while L04 retains approved business knowledge.

## Approved responsibilities

| ID | Responsibility | Design and boundaries |
| --- | --- | --- |
| L02.1 | Source Registry | Track explicit customer registration and authorisation, source identity, business and technical ownership, technology, declared and authorised scopes, connection method, refresh requirements and lifecycle. Keep credentials separate and track connectivity, permissions and dataset qualification independently. Unavailable coverage remains explicit. |
| L02.2 | Connection and Access Management | Use dedicated least-privilege integration identities and separate credential storage. Enforce revocation, record and propagate permission and connectivity changes, and respect source-level controls. Databricks governance complements those controls for agent consumption. Credential technology remains a physical design choice. |
| L02.3 | Source-specific Adapters | Specialise by source technology and standardise outputs. Start with Odoo, tabular files, documents and configuration files. Adopt additional adapters or managed mechanisms when demonstrated requirements justify them. |
| L02.4 | Metadata Extraction | Observe metadata first, within authorised scope. Version structure, declared relationships, descriptions, operational metadata, visibility and provenance. Use bounded inspection when file or document structure requires it. Mark observed facts, inferred structure and unavailable metadata distinctly. Visibility loss alone provides no evidence of schema deletion. |
| L02.5 | Data Extraction | Take an initial full snapshot, then scheduled incremental batches and periodic reconciliation against comparable authorised snapshots. Configure cadence by business freshness, source constraints and cost. Preserve source values, provenance, completeness and freshness. Retry idempotently and distinguish inaccessible records from deleted records. |
| L02.6 | Source Qualification | Apply deterministic dataset and purpose-specific checks for completeness, validity, uniqueness, relationships, freshness, availability and source constraints. Configure thresholds and retain check evidence and reasons. Publish qualified, restricted or quarantined states. Keep defective data under restricted investigation access and reassess on new extraction. Business disagreement alone does not justify quarantine. Mizan owns the fitness-for-purpose decision. |
| L02.7 | Checkpoint Management | Keep durable source/dataset checkpoints with the successful watermark, run ID, schema and authorisation-scope versions, snapshot reference and status. Advance after verified persistence, including safely persisted quarantined data. Qualification independently determines eligibility for consumption. Retain prior progress on failure, retry idempotently, prevent overlapping runs per dataset and reconcile periodically. Candidate cursors are modification time plus stable ID for Odoo, and fingerprint or version for files. |
| L02.8 | Versioned Source Inventory | Publish governed observations to L03 and L05. Record technical identifiers, structure, declared relationships, visibility, qualification reasons, freshness, provenance, history and coverage as available, unavailable, restricted or unassessed. Retain history within permission and retention rules. Material changes trigger scoped reassessment. L02.1 owns registration and authority, while the inventory owns observations. |

The connection manager resolves the registered scope before the adapter performs metadata-first observation and data extraction. Verified persistence enables checkpoint advance and independent qualification. Persisted observations and qualification evidence feed the versioned inventory. Failed persistence retains the last durable checkpoint. Only comparable authorised coverage supports a deletion determination. [Editable logical flow](diagrams/l02-connector-framework.mmd) · [Editable extraction and recovery sequence](diagrams/l02-extraction-sequence.mmd)

## Architectural decisions and alternatives

| Decision | Alternative considered | Rationale, limits and reconsideration |
| --- | --- | --- |
| Explicit registration with scoped technical discovery | Autonomous broad discovery | Preserves customer authority and least privilege. Discover automatically only within the granted scope. |
| Specialised Odoo and file adapters with standardised outputs | Universal ERP interface | Keeps physical source differences inside adapters and gives downstream consumers a shared observation contract. Add adapters on demonstrated demand. |
| Initial snapshot, scheduled increments and periodic reconciliation | Streaming, brokers or early CDC/webhooks | Current POC has no latency requirement that justifies streaming or streaming readiness. Reuse relevant spike patterns. Defer CDC and webhooks. Consider federation, MCP, database access and managed ingestion where justified. Reopen streaming through an ADR when a demonstrated freshness requirement warrants it. |
| Dataset- and purpose-specific qualification with persistent reasons | Source-wide trust or exclusion | Preserves evidence and allows scoped restrictions, quarantine and reassessment. Legitimate disagreement remains available for business interpretation. |
| Prefer native Databricks capabilities and supplement verified gaps | Custom cataloguing, checkpointing and quality infrastructure | Prefer Unity Catalog for native cataloguing, access and lineage. Reuse managed metadata persistence, transactions, checkpoints and quality capabilities where sufficient. Verify Unity Catalog, Delta, ontology and semantic mappings, external-source gaps, entitlements and costs at G4. |

EXP-L01-001 demonstrated scoped Odoo reads, ordinary write denial, pagination, replay and deletion reconciliation in isolated synthetic conditions. It informs L02 design and does not establish production least privilege, revocation, field or record isolation, or CDC guarantees. [Measured spike and deviations](ERP_SPIKE_RESULTS.md)

## Implementation acceptance criteria

The canonical L02 page records these criteria as proposed. Implementation and measurement remain pending.

| Gate | Required evidence |
| --- | --- |
| Authorisation | Approved source and scope, dedicated least-privilege identity, revocation stops retrieval, and no unrestricted agent credentials |
| Adapters | Odoo and CSV/XLSX, PDF/Markdown and JSON/YAML with observed metadata, provenance and complete, partial or restricted status |
| Extraction | Initial snapshot, scheduled increments, comparable-scope deletion reconciliation and preserved source values |
| Recovery | Failed persistence retains the checkpoint, retries are safe, duplicates are prevented and dataset runs cannot overlap |
| Qualification | Deterministic purpose-specific checks, persistent reasons and history, restricted quarantine and reassessment |
| Inventory | Versioned observations, distinction between visibility or scope changes and deletion, coverage, freshness and material-change handoff |
| Boundaries | L03 interpretation separate from L02 observation, L04 approval separate, and Databricks capabilities, entitlements and costs verified at G4 |

## Related records

- [Logical architecture index](LOGICAL_ARCHITECTURE.md)
- [L01 synthetic source boundary](L01_LOGICAL_DESIGN.md)
- [Mandatory documentation stage-exit gate](AGENTS.md#mandatory-lxx-documentation-stage-exit-gate)
