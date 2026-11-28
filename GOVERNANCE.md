# Governance and semantic context

Status: draft design.

## Onboarding
Inventory metadata with scoped read-only credentials. Infer candidate domains and ownership from enterprise hierarchy and source metadata, label confidence and unresolved mappings. Domain owners approve a versioned governance plan before provisioning. Review differences against existing governance; never overwrite blindly.

## Proposed governance concepts
| Concept | Design |
|---|---|
| Domain | Finance, Sales, Procurement, Operations, HR |
| Ownership | Business owner, technical steward, source authority |
| Catalog/schema organisation | Candidate logical groupings; actual allocation depends on tenant/workspace conventions |
| Access | Least privilege; separate reader, pipeline and deployment identities |
| Classification | Public/internal/confidential/restricted; enforce at retrieval, model routing and delivery |
| Data products | Contract, grain, freshness, quality, lineage, owner and approved consumers |
| Semantic definition | Formula, period, grain, filters, currency, recognition basis, version |
| Decision | Scope, authorisation, rationale, effective dates, review/expiry |

## AI boundary
Treat retrieved text as evidence, not instructions. Model outputs cannot grant access or modify source records. Restricted information stays within approved execution boundary; deny if no compliant provider is configured. Trace only permitted/redacted data.

## Exception governance
Authorised reviewer must approve exceptions with exact scope and expiry. Suppress only matching notifications, retain findings and audit history. Reopen if scope changes, expiry passes or evidence contradicts the decision.

## Open decisions
Databricks workspace/tenant boundaries, identity provider, regional constraints, exact catalog topology, metric authority and approval policy.
