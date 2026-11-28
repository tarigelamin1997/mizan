# ERP feasibility spike — EXP-L01-001, v1.0

Status: approved direction to experiment; results not yet measured. Candidates: Odoo Community and ERPNext. OFBiz excluded by decision (Java/learning overhead without demonstrated compensating benefit). This is an isolated feasibility spike, not production implementation. Timebox: 4–6 working hours, split fairly; record blockers rather than extending silently.

## Hypothesis
A native ERP can execute realistic transactions while Mizan's read-only connector extracts sufficient structure and facts. Assess both with identical logical business inputs, equivalent versions/modules and the same machine. Pin actual image versions and record host resources, setup time, configuration differences and test timestamps. Run sequentially to avoid resource competition. Synthetic test identities only.

## Common scenario
Create customer, product, warehouse and opening stock of 100 units. Sell 10 units at SAR 100 each, zero tax for the simplified test, ship, issue SAR 1,000 invoice, record full payment. Expected closing stock 90; outstanding invoice 0; balanced ledger postings; linked source documents. Record valuation method and opening stock cost separately; configure equivalent chart of accounts. Execute supported native workflows, never manually insert derived ledger or stock entries.

Incremental scenario: create additional order, change permitted draft attribute, cancel a draft/submitted document according to native rules, delete a disposable draft where supported. Verify distinctions among cancellation, deletion and new records, replay, checkpoint recovery and reconciliation.

## Tests
| ID | Method | Evidence / acceptance |
|---|---|---|
| T01 | Deploy pinned version, configure and reset | Running ERP, time, image/version, reset outcome |
| T02 | Separate synthetic writer and read-only reader | Authorised reads work; ordinary write permission denied for reader in disposable environment |
| T03 | Enumerate relevant entities/fields/types/links | Metadata extracts and relationship mapping for order, item, delivery, invoice, payment, stock |
| T04 | Execute native workflow programmatically | Linked records, inventory and accounting outcomes match scenario |
| T05 | Extract records with pagination and stable identifiers | Complete counts, links, timestamps and provenance |
| T06 | Observe incremental changes and reconcile | Create/update/cancel/delete coverage, dedupe, recovery; document polling/webhook/CDC limitations |
| T07 | Repeat reset and same scenario | Semantic equivalence, stable scenario keys (native IDs may differ) |
| T08 | Measure resources and effort | Idle/peak RAM, CPU, disk, hands-on minutes, blockers; same conditions |

## Mandatory gates
Required open-source edition/module availability and acceptable licence; supported native workflow; authorised read-only retrieval and isolation; sufficient metadata; repeatable test instance. Fail or unknown gate precludes final selection until resolved; no numerical score overrides a gate.

## Scoring
| Criterion | Weight | Evidence |
|---|---:|---|
| API accessibility | 20 | T02/T05 |
| Metadata discovery | 20 | T03 |
| Business workflow automation | 15 | T04 |
| Incremental extraction | 15 | T06 |
| Engineering and maintenance effort | 15 | T01/T07 and measured hands-on effort |
| Adoption/ecosystem maturity | 10 | Dated comparable indicators and documentation |
| Resource consumption | 5 | T08 |

Score each 0–5: 0 unavailable; 1 severe limitations; 2 partial with substantial work; 3 acceptable; 4 strong with minor gaps; 5 fully meets target with low overhead. Unknown is NOT zero: mark untested, do not publish final total until evidence complete. Weighted total = sum(weight × rating/5). Record rationale and evidence per rating. Tie or <5 points difference: prefer lower maintenance effort, or run targeted follow-up.

## Sensitivity analysis
Recompute with these alternate weights (API, metadata, workflow, incremental, effort, adoption, resources): adoption-first 15/15/15/10/15/25/5; engineering-first 15/15/15/15/30/5/5; discovery-first 20/30/15/15/10/5/5. Vary uncertain scores by ±1 within 0–5. Show whether ranking flips, identify decisive assumptions, and record revision if parameters change; retain original baseline.

## Deliverables and workspace
Use VS Code + Codex for the isolated spike; keep candidate-specific fixtures/scripts/evidence under experiments/erp-spike, no credentials or customer data in Git. Compare results here in architecture review, update Notion L01/ADR and decide first ERP. No Mizan application implementation or Databricks provisioning authorised by this spike.

