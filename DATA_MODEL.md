# Canonical enterprise model (draft)

Logical model; not a physical Databricks schema. Every record has stable source ID, source system, source version or extraction timestamp and tenant scope. Money uses decimal and currency; timestamps include business date/time zone where relevant.

| Entity | Grain / key | Relationships |
|---|---|---|
| Department | department_id | Parent department (optional), owner employee |
| Employee | employee_id | Department, manager employee (optional) |
| Customer / Supplier | customer_id / supplier_id | Independent counterparties |
| Product | product_id | Unit, category |
| Warehouse | warehouse_id | Operations domain |
| Sales order | order_id | Customer, sales owner, currency, status |
| Sales order line | order_id + line_id | Product, quantity, price, discount |
| Delivery line | delivery_line_id | Sales order line, warehouse, quantity |
| Invoice / invoice line | invoice_id / invoice_line_id | Customer, order line, billed quantity and amount |
| Payment | payment_id | Customer or supplier, currency |
| Payment allocation | allocation_id | Payment, invoice, allocated amount |
| Journal entry / line | entry_id / journal_line_id | Account, source document, debit/credit |
| Purchase order / line | po_id / po_line_id | Supplier, product |
| Receipt line | receipt_line_id | Purchase line, warehouse |
| Stock movement | movement_id | Product, warehouse, source event, signed quantity |
| Manufacturing order | manufacturing_id | Output product, status; input/output movements |
| Payroll record | employee_id + pay_period | Department, compensation components |
| Policy | policy_id + version | Scope, effective dates, owner, document |
| Metric definition | metric_id + version | Grain, filters, currency, period, formula, owner |
| Finding | finding_id | Detector, comparable scope, evidence, state |
| Decision | decision_id | Finding, approver, rationale, scope, validity |

## Baseline invariants
- All foreign keys resolve; hierarchy has no cycles.
- Order totals equal summed lines; compare invoice only against eligible fulfilled/billed quantities, taxes and adjustments.
- Journal entries balance by currency; no duplicate posting.
- Inventory opening balance plus movements equals closing balance; reservations are separate from actual stock.
- Payment allocations do not exceed payments or outstanding amounts unless modelled credit exists.
- Policy applicability uses effective dates, department, role and authorised exceptions.
- Compare metric definitions before comparing values: grain, period, currency, filters, recognition basis, source freshness.

Business dictionaries and schema mapping are versioned. Physical layout to be decided after confirming Databricks environment.

L01's vendor-independent blueprint and deterministic baseline validation use the logical entities and invariants above. Native Odoo schemas stay behind the synthetic writer and the authorised L02 read boundary. Evaluation labels belong to the isolated L01.8 registry. [L01 responsibilities](L01_LOGICAL_DESIGN.md#approved-responsibilities)
