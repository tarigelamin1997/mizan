# Architecture — Databricks-first

Status: design proposal, no deployment yet.

## Boundaries
1. Connector adapters expose approved source metadata and read-only snapshots.
2. Discovery proposes domains, entities, relationships, owners and classifications; unknowns are explicit.
3. Approval workflow reviews governance and semantic plans; separate deployment principal applies approved plans.
4. Databricks foundation stores raw snapshots, standardises entities, publishes quality-checked domain products and governed metric definitions.
5. Context engine assembles permission-filtered facts, definitions, policy passages and valid decisions.
6. Detector engine runs deterministic rules or evidence-constrained AI interpretation; uncertain findings abstain or request review.
7. Findings registry deduplicates by stable issue identity; delivery respects preferences; approved decisions become scoped memory.
8. Scheduled cycles independently verify findings; monitoring and evaluation track quality, cost and latency.

## Platform decisions
Prefer Delta Lake, Unity Catalog, managed pipelines/orchestration, governed metrics, retrieval and MLflow when suitable and available. Confirm entitlements and cost before selecting exact services. Keep provider-specific provisioning behind adapters. No requirement to deploy all services in the first slice.

## Integration contract
Connector receives authorised scope; emits metadata inventory, source snapshot references, schema/version, provenance and classification. No arbitrary production writes. Simulator and eventual Odoo adapter share this contract. Source-specific transformations stay separate from domain semantics.

## First slice
Small sales/finance/operations dataset and discount policy; approved model; two detectors; evidence and owner routing; one correction, one approved exception, one unresolved finding across two cycles.

## Diagrams
See [system context](diagrams/system-context.mmd), [onboarding](diagrams/onboarding.mmd), [order to cash](diagrams/order-to-cash.mmd), [issue lifecycle](diagrams/issue-lifecycle.mmd), [test pipeline](diagrams/synthetic-data.mmd).
