# L01 ERP feasibility — preliminary research, 28 November 2026

Current decision: Odoo Community 19 approved for initial synthetic L01 use. The preliminary research below is historical. [Approved Notion decision](https://app.notion.com/p/426b71eeacba81ec882eee61acc92d82)

## ADR-L01-001
Simulate the whole enterprise; reuse mature ERP transaction logic rather than duplicate it. Scenario orchestrator drives synthetic workflows in a dedicated test ERP, simulates external departmental sources, validates baseline, injects controlled deviations and retains isolated truth. Design for evolving enterprise; deliver snapshots first. Reconsider if no ERP meets workflow/reset/extraction requirements.

The custom event-driven alternative offered deterministic control but duplicated accounting, inventory and sales behaviour. Native workflows reduce duplication and introduce ERP-specific setup, versioning, API coverage and repeatability trade-offs.

## ADR-L01-002 — Initial ERP transaction engine

Approved by Tarig on 28 November 2026. Use Odoo Community 19 as the initial L01 native transaction engine. Retain ERPNext as a reference for vendor-independent L02 design. Exclude Apache OFBiz due to expected Java and learning overhead without demonstrated benefit. The decision is scoped to internal synthetic use and can be revisited. See the [approved design](L01_LOGICAL_DESIGN.md).

EXP-L01-001 confirmed scoped order-to-cash, metadata discovery, reader access, pagination, checkpoint recovery, deletion reconciliation and reproducibility for both candidates. Each closed with 90 of 100 units, settled SAR 1,000 with zero residual and balanced invoice/payment journals. Odoo and ERPNext respectively took 104.3 and 171.9 seconds for cached fresh-repeat startup, peaked at approximately 278 and 583 MiB sampled idle RAM, and peaked at 292 and 915 MiB sampled workflow RAM. These observations are directional. Windows paging, configuration and request workload differed. [Measured evidence and deviations](ERP_SPIKE_RESULTS.md)

Odoo met the tested business outcomes, had stronger observed GitHub engagement and lower sampled resource use, and fits the familiar PostgreSQL ecosystem. ERPNext offered useful metadata interfaces. GitHub engagement is an adoption signal with limited scope. Comparable hands-on effort was unmeasured. The observed accounting outcomes did not establish full ledger equivalence. Ordinary write denial was observed. Production least privilege, field and record isolation and customer API entitlement remain L02 acceptance issues.

Odoo Community core is LGPL-3.0 and ERPNext is GPL-3.0. The approved decision treats independent API integration as suitable for current internal testing. Review commercial redistribution and module licensing before release.

### Review judgment and sensitivity

Subjective ratings on a 1–5 scale, Odoo / ERPNext, in protocol order. API 4/5, metadata 4/5, automation 5/5, incremental 4/4, effort 5/3, adoption 5/4 and resources 5/3. The effort ratings represent engineering judgment.

| Weight profile | Odoo | ERPNext |
| --- | ---: | ---: |
| Baseline | 89% | 87% |
| Adoption-first | 92% | 85% |
| Engineering-first | 91% | 82% |
| Discovery-first | 87% | 90% |

Discovery-first reverses the ranking. Baseline separation is two points. Reconsider if metadata coverage, required workflows, licensing, customer API accessibility or connector maintainability obstruct the scope. The canonical decision records profile scores. Individual uncertainty perturbations are not recorded there. [Scoring protocol](ERP_SPIKE_PROTOCOL.md)

## Historical candidate comparison

| Candidate | Adoption signals | Integration | Workflow | Engineering caveat |
|---|---|---|---|---|
| ERPNext | ~41.6k GitHub stars; vendor claims 30k+ companies | Frappe REST v2 metadata and documents; document webhooks | Documented order/delivery/invoice/payment | Multi-service container stack; validate HR module and exact version |
| Odoo Community | ~56k stars; vendor claims 28m users | JSON-2 and legacy RPC, model metadata | Invoicing on order/delivery policy | Confirm self-hosted Community API and accounting functionality; PostgreSQL |
| Apache OFBiz | Comparable adoption unverified | Entity/service engines; verify external API | ERP suite; prove workflow | Java ecosystem, greater expected learning effort |

The preliminary shortlist originally put ERPNext first, followed by Odoo, with OFBiz as a reserve. OFBiz was subsequently excluded, and ADR-L01-002 superseded this shortlist. The vendor figures have different denominators. GitHub stars measure developer interest.

## Mandatory experiment
1. Version pinned, local isolated instance, repeatable reset.
2. Native order-to-cash: order, delivery, invoice, payment; verify accounting and inventory consequences.
3. Read-only service identity retrieves metadata, relationships, records and pagination.
4. Incremental changes: demonstrate update, deletion/cancellation reconciliation, retry/idempotency; distinguish webhooks from durable CDC.
5. Validate repeatable seed and stable scenario identities, no evaluation truth exposure.
6. Validate required edition/modules/licensing; measure setup time, resource use, API effort.
7. Compare adoption and ecosystem maturity separately; do not equate popularity with technical suitability.

## Source references
- https://docs.frappe.io/framework/user/en/guides/integration/rest_api
- https://docs.frappe.io/erpnext/payment-entry
- https://docs.frappe.io/framework/user/en/guides/integration/webhooks
- https://frappe.io/ERPNext
- https://github.com/frappe/erpnext
- https://github.com/frappe/frappe_docker
- https://www.odoo.com/documentation/19.0/developer/misc/api/odoo.html
- https://www.odoo.com/page/about-us
- https://github.com/odoo/odoo
- https://ofbiz.apache.org/

## Diagram
[ERP reuse](diagrams/l01-erp-reuse.mmd)


## Decision update
Apache OFBiz eliminated by Tarig; Odoo Community and ERPNext only. Historical comparison above retained. See ERP_SPIKE_PROTOCOL.md and ERP_SPIKE_RESULTS.md.
