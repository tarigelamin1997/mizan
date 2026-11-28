# Synthetic enterprise

Status: L01 scope and logical responsibilities are approved. Detailed fixture targets remain configurable. [Approved L01 design](L01_LOGICAL_DESIGN.md)

## Fictional customer
Manufacturing and distribution company with one legal entity, multiple warehouses, and Finance/Accounting, Sales, Procurement, Operations and HR. Operations contains warehouse and manufacturing functions. Each department has an accountable lead. Cross-domain processes have explicit owners.

| Domain | Business process | Main records |
|---|---|---|
| Sales | Order to cash | Customers, orders, deliveries |
| Finance | Billing, settlement, accounting | Invoices, payments, journals |
| Procurement | Purchase to pay | Suppliers, purchase orders, receipts |
| Operations | Inventory and production | Warehouses, stock movements, manufacturing orders |
| HR | Workforce and payroll | Employees, reporting hierarchy, payroll |

## Generator design
Use a vendor-independent blueprint, deterministic seed and controllable clock. Orchestrate master data and business activities, and let Odoo Community 19 produce native accounting and inventory records. Independently simulate departmental documents, reports and configuration. Verify the clean baseline before applying variants and keep evaluation truth isolated. Use synthetic data throughout.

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

## Connector boundary

L02 reads authorised Odoo and independent sources through its read-only identity. The L01 adapter uses a separate synthetic writer and stays outside L02. Keep vendor-specific physical schemas outside the canonical blueprint.
