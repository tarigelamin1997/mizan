# L01 ERP feasibility — preliminary research, 28 November 2026

Status: preferred reuse strategy; ERP selection pending. No runtime verification.

## ADR-L01-001
Simulate the whole enterprise; reuse mature ERP transaction logic rather than duplicate it. Scenario orchestrator drives synthetic workflows in a dedicated test ERP, simulates external departmental sources, validates baseline, injects controlled deviations and retains isolated truth. Design for evolving enterprise; deliver snapshots first. Reconsider if no ERP meets workflow/reset/extraction requirements.

| Candidate | Adoption signals | Integration | Workflow | Engineering caveat |
|---|---|---|---|---|
| ERPNext | ~41.6k GitHub stars; vendor claims 30k+ companies | Frappe REST v2 metadata and documents; document webhooks | Documented order/delivery/invoice/payment | Multi-service container stack; validate HR module and exact version |
| Odoo Community | ~56k stars; vendor claims 28m users | JSON-2 and legacy RPC, model metadata | Invoicing on order/delivery policy | Confirm self-hosted Community API and accounting functionality; PostgreSQL |
| Apache OFBiz | Comparable adoption unverified | Entity/service engines; verify external API | ERP suite; prove workflow | Java ecosystem, greater expected learning effort |

Vendor figures are not directly comparable. GitHub stars are developer interest, not customer counts. First feasibility candidate ERPNext; Odoo close second, OFBiz reserve. No final ranking by measured results.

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
