# Synthetic enterprise

Status: proposed detailed design, consistent with agreed vision.

## Fictional customer
Manufacturing and distribution company; Finance/Accounting, Sales, Procurement, Operations, HR. Operations contains warehouse and manufacturing functions. Each department has an accountable lead; cross-domain processes have explicit owners.

| Domain | Business process | Main records |
|---|---|---|
| Sales | Order to cash | Customers, orders, deliveries |
| Finance | Billing, settlement, accounting | Invoices, payments, journals |
| Procurement | Purchase to pay | Suppliers, purchase orders, receipts |
| Operations | Inventory and production | Warehouses, stock movements, manufacturing orders |
| HR | Workforce and payroll | Employees, reporting hierarchy, payroll |

## Generator design
Independent seeded Python simulator; configure scale, date range, seed, currency and scenario set. Generate master data first, then chronological process events, derived accounting and inventory records, then documents and metadata. Validate clean baseline before introducing anomalies. Outputs: Parquet tables, human-readable policies, source metadata, and isolated evaluation truth. No actual personal data.

| Entity | Configurable target |
|---|---:|
| Departments | 5 |
| Employees | 500 |
| Customers | 5,000 |
| Suppliers | 200 |
| Products | 1,000 |
| Sales orders | 50,000 |
| History | 12 months |

Start with much smaller fixtures for tests. Use deterministic IDs, decimal money, UTC timestamps and explicit currency. Generate consistent lifecycle states and realistic exceptions (partial fulfillment, returns, timing differences). Do not treat legitimate timing differences as errors.

## Business scenarios
Order-to-cash, purchase-to-pay, inventory reconciliation, manufacturing consumption/output, payroll policy verification. First slice: order-to-cash and discount policy, then extend.

## Future connector
Odoo is a candidate, not current dependency. Map its authorised metadata and records to canonical contracts without coupling business logic to its physical schema.
