"""Synthetic order-to-cash exercise run within the pinned Frappe bench."""

import json
import os
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import frappe
from frappe.core.doctype.user.user import generate_keys
from frappe.permissions import add_permission
from frappe.utils import nowdate, now_datetime
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note, make_sales_invoice
from erpnext.setup.setup_wizard.setup_wizard import setup_complete


COMPANY = "Synthetic Enterprise"
KEY = "EXP-L01-001"
READER = "exp-reader@example.invalid"
WRITER = "exp-writer@example.invalid"
TYPES = ("Sales Order", "Sales Order Item", "Item", "Delivery Note", "Delivery Note Item",
         "Sales Invoice", "Sales Invoice Item", "Payment Entry", "Stock Ledger Entry", "GL Entry")


def report(test, **evidence):
    print(json.dumps({"test": test, **evidence}, default=str), flush=True)


def insert(doctype, **values):
    return frappe.get_doc(dict(doctype=doctype, **values)).insert()


def request(credentials, path, method="GET", values=None):
    token = f"{credentials['api_key']}:{credentials['api_secret']}"
    data = json.dumps(values).encode() if values is not None else None
    req = Request(f"http://frontend:8080/api/{path}", data=data, method=method,
                  headers={"Authorization": f"token {token}", "Content-Type": "application/json"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)["data"]


def setup():
    year = now_datetime().year
    if not frappe.db.exists("Company", COMPANY):
        setup_complete(frappe._dict(
            country="Saudi Arabia", currency="SAR", company_name=COMPANY,
            company_abbr="EXP", fy_start_date=f"{year}-01-01", fy_end_date=f"{year}-12-31",
            chart_of_accounts="Standard", domain="Distribution",
            bank_account="Synthetic Bank", timezone="Asia/Riyadh", language="English",
        ))
    company = frappe.get_doc("Company", COMPANY)
    assert company.default_currency == "SAR"
    warehouse = frappe.db.get_value("Warehouse", {"name": "Stores - EXP", "company": COMPANY})
    if not warehouse:
        warehouse = frappe.db.get_value("Warehouse", {"company": COMPANY, "is_group": 0})
    assert warehouse
    role = "Experiment Reader"
    if not frappe.db.exists("Role", role):
        insert("Role", role_name=role, desk_access=1)
    for doctype in TYPES:
        if not frappe.get_meta(doctype).istable and not frappe.db.exists(
            "Custom DocPerm", {"parent": doctype, "role": role}
        ):
            add_permission(doctype, role, ptype="read")
    for identity, roles in ((READER, [role]), (
        WRITER, ["Sales Manager", "Stock Manager", "Accounts Manager",
                 "Sales User", "Stock User", "Accounts User", "Item Manager"]
    )):
        if not frappe.db.exists("User", identity):
            insert("User", email=identity, first_name=identity.split("@")[0],
                   enabled=1, user_type="System User", send_welcome_email=0,
                   roles=[{"role": item} for item in roles])
        else:
            frappe.get_doc("User", identity).add_roles(*roles)
    credentials = generate_keys(READER)
    frappe.db.commit()
    report("configuration", currency=company.default_currency, chart="Standard",
           warehouse=warehouse, perpetual_inventory=company.enable_perpetual_inventory)
    return company, warehouse, credentials


def run():
    company, warehouse, credentials = setup()
    frappe.set_user(WRITER)
    prior_customer = frappe.db.get_value("Customer", {"customer_name": "Synthetic Customer"})
    customer = frappe.get_doc("Customer", prior_customer) if prior_customer else insert(
        "Customer", customer_name="Synthetic Customer", customer_type="Company",
        customer_group="Commercial", territory="Saudi Arabia"
    )
    sku = f"{KEY}-ITEM"
    item = frappe.get_doc("Item", sku) if frappe.db.exists("Item", sku) else insert(
        "Item", item_code=sku, item_name="Synthetic Item", item_group="Products",
        stock_uom="Nos", is_stock_item=1, valuation_method="FIFO"
    )
    opening_account = frappe.db.get_value("Account", {
        "account_type": "Temporary", "company": COMPANY, "is_group": 0,
    })
    assert opening_account
    prior_opening = frappe.db.get_value("Stock Reconciliation", {
        "purpose": "Opening Stock", "company": COMPANY, "docstatus": 1,
    })
    if prior_opening:
        opening = frappe.get_doc("Stock Reconciliation", prior_opening)
    else:
        opening = insert("Stock Reconciliation", purpose="Opening Stock", company=COMPANY,
                         expense_account=opening_account, posting_date=nowdate(),
                         items=[{"item_code": item.name, "warehouse": warehouse, "qty": 100,
                                 "valuation_rate": 40}])
        opening.submit()
    quantity = frappe.db.get_value("Bin", {"item_code": item.name, "warehouse": warehouse}, "actual_qty")
    assert quantity == 100

    def order(suffix):
        return insert("Sales Order", company=COMPANY, customer=customer.name,
                      currency="SAR", transaction_date=nowdate(), delivery_date=nowdate(),
                      po_no=f"{KEY}-{suffix}", set_warehouse=warehouse,
                      taxes_and_charges="", taxes=[],
                      items=[{"item_code": item.name, "warehouse": warehouse, "qty": 10, "rate": 100}])

    prior_sale = frappe.db.get_value("Sales Order", {"po_no": f"{KEY}-O2C"})
    sale = frappe.get_doc("Sales Order", prior_sale) if prior_sale else order("O2C")
    prior_probe = frappe.db.get_value("Sales Order", {"po_no": f"{KEY}-ACL-WRITER"})
    if prior_probe:
        probe = frappe.get_doc("Sales Order", prior_probe)
    else:
        probe = order("ACL")
        probe.po_no = f"{KEY}-ACL-WRITER"
        probe.save()
    frappe.db.commit()
    frappe.set_user(READER)
    sales_resource = f"resource/{quote('Sales Order')}"
    assert request(credentials, f"{sales_resource}/{quote(sale.name)}")["name"] == sale.name
    denied = False
    try:
        request(credentials, f"{sales_resource}/{quote(probe.name)}", "PUT", {"po_no": "denied-probe"})
    except HTTPError as error:
        if error.code != 403:
            raise
        denied = True
    assert denied and request(credentials, f"{sales_resource}/{quote(probe.name)}")["po_no"] == f"{KEY}-ACL-WRITER"
    report("T02", allowed_read=True, ordinary_write_denied=denied, unchanged=True,
           entry_point="Frappe HTTP resource API")

    metadata = {}
    for doctype in TYPES:
        meta = request(credentials, f"v2/doctype/{quote(doctype)}/meta")
        metadata[doctype] = [
            {"field": field["fieldname"], "type": field["fieldtype"], "link": field.get("options")}
            for field in meta["fields"]
            if field["fieldtype"] not in {"Section Break", "Column Break", "Tab Break"}
        ]
    report("T03", metadata=metadata, entry_point="Frappe v2 HTTP metadata API")
    frappe.set_user(WRITER)
    frappe.delete_doc("Sales Order", probe.name)
    if sale.docstatus == 0:
        sale.submit()
    delivery = make_delivery_note(sale.name)
    delivery.insert()
    delivery.submit()
    invoice = make_sales_invoice(sale.name)
    invoice.insert()
    invoice.submit()
    assert company.default_bank_account
    payment = get_payment_entry("Sales Invoice", invoice.name, bank_account=company.default_bank_account)
    payment.reference_no = f"{KEY}-PAYMENT"
    payment.reference_date = nowdate()
    payment.insert()
    payment.submit()
    invoice.reload()
    closing = frappe.db.get_value("Bin", {"item_code": item.name, "warehouse": warehouse}, "actual_qty")
    vouchers = [opening.name, delivery.name, invoice.name, payment.name]
    ledger = frappe.get_all("GL Entry", filters={"voucher_no": ["in", vouchers]},
                            fields=["voucher_no", "debit", "credit"])
    balances = {
        voucher: round(sum(row.debit - row.credit for row in ledger if row.voucher_no == voucher), 2)
        for voucher in vouchers
    }
    assert closing == 90 and invoice.grand_total == 1000 and invoice.outstanding_amount == 0
    assert {row.voucher_no for row in ledger} == set(vouchers) and all(value == 0 for value in balances.values())
    assert delivery.items[0].against_sales_order == sale.name and invoice.items[0].sales_order == sale.name
    assert payment.references[0].reference_name == invoice.name
    report("T04", opening_quantity=100, opening_cost=40, closing_quantity=closing,
           total=invoice.grand_total, residual=invoice.outstanding_amount, currency=invoice.currency,
           order=sale.name, delivery=delivery.name, invoice=invoice.name, payment=payment.name,
           journal_balances=balances)
    draft = order("DELETE")
    frappe.db.commit()
    frappe.set_user(READER)
    fields = ["name", "po_no", "docstatus", "modified"]
    filters = {"po_no": ["like", f"{KEY}-%"]}
    def list_records(doctype, scope, columns, offset=0, limit=20):
        args = urlencode(dict(filters=json.dumps(scope), fields=json.dumps(columns),
                              order_by="name asc", limit_start=offset, limit_page_length=limit))
        return request(credentials, f"resource/{quote(doctype)}?{args}")

    def list_orders(scope, offset=0, limit=20):
        return list_records("Sales Order", scope, fields, offset, limit)

    extracts = {}
    scopes = {
        "Sales Order": (filters, fields),
        "Item": ({"name": item.name}, ["name", "item_code", "modified"]),
        "Delivery Note": ({"name": delivery.name}, ["name", "customer", "modified"]),
        "Sales Invoice": ({"name": invoice.name}, ["name", "customer", "modified"]),
        "Payment Entry": ({"name": payment.name}, ["name", "party", "modified"]),
        "Stock Ledger Entry": ({"item_code": item.name, "warehouse": warehouse},
                               ["name", "item_code", "voucher_no", "actual_qty", "modified"]),
        "GL Entry": ({"voucher_no": ["in", vouchers]},
                     ["name", "account", "voucher_no", "debit", "credit", "modified"]),
    }
    for doctype, (scope, columns) in scopes.items():
        expected = frappe.db.count(doctype, scope)
        records = [
            row
            for offset in range(expected)
            for row in list_records(doctype, scope, columns, offset, 1)
        ]
        assert len({row["name"] for row in records}) == expected
        assert not list_records(doctype, scope, columns, expected, 1)
        extracts[doctype] = {"expected_count": expected, "records": records}
    rows = extracts["Sales Order"]["records"]
    assert {row["name"] for row in rows} == {sale.name, draft.name}
    report("T05", page_size=1, extracts=extracts, source="Frappe frontend HTTP resource API")
    watermark = max(row["modified"] for row in rows)
    frappe.set_user(WRITER)
    new = order("NEW")
    new.po_no = f"{KEY}-UPDATED"
    new.save()
    cancelled = order("CANCEL")
    cancelled.submit()
    cancelled.cancel()
    frappe.delete_doc("Sales Order", draft.name)
    frappe.db.commit()
    frappe.set_user(READER)
    changed = {**filters, "modified": [">=", watermark]}
    page = list_orders(changed, limit=1)
    rest = list_orders(changed, offset=1)
    replay = list_orders(changed)
    final = list_orders(filters)
    lookup = {row["name"]: row for row in final}
    deleted = {row["name"] for row in rows} - lookup.keys()
    assert page + rest == replay and {row["name"] for row in [*page, *rest, *replay]} == {row["name"] for row in replay}
    assert deleted == {draft.name} and lookup[cancelled.name]["docstatus"] == 2
    assert lookup[new.name]["po_no"] == f"{KEY}-UPDATED"
    report("T06", watermark=watermark, deleted=sorted(deleted), final=final,
           durable_checkpoint_tested=False, deletion_detection="complete in-scope snapshot comparison")


if __name__ == "__main__":
    started = time.monotonic()
    os.chdir(Path.cwd() / "sites")
    frappe.init(site="frontend", sites_path=".")
    frappe.connect()
    frappe.set_user("Administrator")
    try:
        run()
        report("timing", scenario_seconds=round(time.monotonic() - started, 2))
    finally:
        frappe.destroy()
