# L01 Enterprise Simulator

Logical design approved 29 November 2026. L01 is strictly synthetic test infrastructure. Production Mizan has no dependency on it. Application implementation and physical deployment remain gated on the wider architecture review. [Approved Notion design](https://app.notion.com/p/426b71eeacba81ec882eee61acc92d82)

## Scope and rationale

Model a fictional manufacturing and distribution company with one legal entity, multiple warehouses, and Finance/Accounting, Sales, Procurement, Operations and HR. Manufacturing and distribution provide richer cross-department scenarios than trading alone. Multi-company support adds initial complexity and is a future extension. Design for an evolving enterprise, starting with a consistent snapshot, then independent sources and controlled variants, then evolving scenarios. Deterministic generation and a controllable clock support regression and temporal variation without an initial streaming dependency.

P0 covers order-to-cash, procure-to-pay and inventory management. P1 covers manufacturing and employee lifecycle. The project's first demonstration focuses on order-to-cash and discount policy. Use small fixtures first and keep scale configurable.

## Approved responsibilities

| ID | Responsibility | Design and boundaries |
| --- | --- | --- |
| L01.1 | Enterprise Blueprint | Vendor-independent scope, geography, currency, hierarchy, scale, business processes and source ecosystem. Keep Odoo schemas outside the blueprint. |
| L01.2 | Scenario Orchestrator | Use a versioned seed and controllable simulation clock to generate business activities and coordinate external representations and the ERP adapter. Preserve a clean baseline before injection. Under the same pinned configuration, reproduce equivalent business outcomes. ERP-generated IDs and timestamps may differ. |
| L01.3 | ERP Adapter | Translate business intentions into supported Odoo application workflows. Explicitly handle failures, retries and duplicate prevention. Reuse suitable spike evidence and code during implementation. Keep the boundary extensible and add vendors when demand and evidence justify them. Defer a universal adapter. |
| L01.4 | Native ERP Transaction Engine | Odoo Community 19 executes native transaction dependencies for the dedicated synthetic instance. Use supported workflows for changes to accounting, stock and linked documents. Direct transactional database writes are prohibited. Keep the test writer separate from the authorised L02 reader. |
| L01.5 | External Source Simulator | Simulate independent departmental perspectives through CSV/XLSX, Markdown/PDF and JSON/YAML. Include financial reports, sales forecasts and targets, procurement policies, operations reports, hierarchy, responsibilities and configuration. Add database or document platforms when their distinct capabilities justify the complexity. Preserve distinct definitions and timing. |
| L01.6 | Baseline Validator | Independently validate deterministic structural, business, financial, cross-source and temporal invariants. Reconcile metrics under their own definitions. Block release on failed mandatory checks and emit a simulator defect report. Preserve clean negative controls. Keep Mizan detector logic and evaluation labels out of baseline validation and L02/L03. |
| L01.7 | Scenario Injection Engine | Apply a versioned, parameterised, deterministic library. Record category, subtype, affected sources and entities, departments and roles, effective period, severity, controlled change, expected evidence and expected behaviour. Cover numeric and semantic contradictions, policy violations, quality failures, legitimate timing and definition differences, and approved exceptions. Start with individual scenarios, then add simultaneous and evolving cases. Preserve the clean baseline, verify each variant and keep labels out of consumer data. The controlled experiments target information integrity. |
| L01.8 | Ground Truth Registry | Isolate and version scenario ID/version, category/subtype, impacted entities/roles, actual truth, evidence available to the authorised reader, discoverable truth, expected behaviour and acceptable alternatives, effective period and resolution state. Separate development and held-out fixtures. Missing evidence cannot prove absence. Only the independent L15 evaluation path joins findings to labels. Use deterministic assertions where possible and rubrics or human judgment for ambiguity. Measure precision, recall, classification, abstention, faithfulness, routing and resolution by category, subtype and department. |

The blueprint and clock feed the orchestrator. The adapter drives the isolated native ERP while the external source simulator produces independent representations. The validator gates release. Scenario injection produces consumer-facing test fixtures for authorised L02 reads and separately records ground truth. L15 receives findings and labels independently. The registry has no runtime access path. The eight responsibilities are logical boundaries and can share deployment units. [Editable L01 flow](diagrams/l01-erp-reuse.mmd) · [Editable fixture and evaluation flow](diagrams/synthetic-data.mmd)

## Implementation acceptance criteria

The canonical L01 page records these criteria as proposed and unmeasured. The comparative ERP spike supplies feasibility evidence for a scoped order-to-cash scenario. Implementation acceptance remains open.

| Gate | Required evidence |
| --- | --- |
| Blueprint and reproducibility | Versioned seed/configuration, repeatable business outcomes and single-company, multi-warehouse scope |
| Native P0 workflows | Order-to-cash, procure-to-pay and inventory through Odoo application interfaces |
| Independent sources | Department reports, policies, hierarchy and configuration with distinct semantics |
| Baseline | Deterministic structural, financial, business, temporal and scoped reconciliation checks pass |
| Injection | Verified reproducible variants, clean controls and scenario taxonomy |
| Truth isolation | Registry inaccessible to runtime, actual and discoverable truth distinguished, held-out cases retained |
| Evaluation handoff | Independent L15 receives predictions and labels, with category-specific metrics and abstention checks |

## Related records

- [ADR-L01-001 and ADR-L01-002](L01_ERP_FEASIBILITY.md)
- [Measured spike results and deviations](ERP_SPIKE_RESULTS.md)
- [Logical architecture index](LOGICAL_ARCHITECTURE.md)
- [Mandatory stage-exit gate](AGENTS.md)
