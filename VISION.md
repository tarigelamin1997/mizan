# Mizan — product vision

Status: agreed design baseline, 28 November 2026. Implementation not started.
Canonical transferable context: https://app.notion.com/p/413b71eeacba8103b38ac5b51afbeb00

Mizan plugs into existing enterprise systems and builds an evolving, governed understanding of the organisation. Cross-department consistency is the first application.

## Product capabilities
- Discover authorised ERP metadata, hierarchy, policies, definitions and existing governance.
- Propose domains, ownership, classifications, access policies and data products; review with accountable owners before provisioning.
- Use a governed semantic layer and task-specific context (facts, policies, provenance, approved decisions).
- Detect numeric contradictions deterministically; use AI for interpretation when needed, with evidence and abstention.
- Route findings, retain approved scoped decisions, and revalidate across cycles.
- Reuse agent infrastructure for future applications.

## Decisions
Databricks-first, not Databricks-locked; retain portable connector and business contracts. Synthetic ERP first, Odoo later. No autonomous production writes or full ERP replacement. Notion holds transferable context, not implementation code.

## First vertical slice
A clean seeded enterprise → injected discrepancies → discovery → reviewed governance → governed products → evidence-backed detection → owner decision → second-cycle verification → measured evaluation.

See [enterprise model](ENTERPRISE_MODEL.md), [data model](DATA_MODEL.md), [architecture](ARCHITECTURE.md), [governance](GOVERNANCE.md), [evaluation](EVALUATION.md).
