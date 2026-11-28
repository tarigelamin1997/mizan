"""Synthetic order-to-cash exercise for the isolated Odoo instance."""

import json
import os
import secrets
from xmlrpc.client import Fault, ServerProxy

from probe import DATABASE, URL


class Odoo:
    def __init__(self, login, password):
        self.password = password
        self.uid = ServerProxy(f"{URL}/xmlrpc/2/common").authenticate(
            DATABASE, login, password, {}
        )
        if not self.uid:
            raise RuntimeError(f"Authentication failed for {login}")
        self.models = ServerProxy(f"{URL}/xmlrpc/2/object")

    def call(self, model, method, *args, **kwargs):
        return self.models.execute_kw(
            DATABASE, self.uid, self.password, model, method, list(args), kwargs
        )

    def get(self, model, domain, fields, **kwargs):
        return self.call(model, "search_read", domain, fields=fields, **kwargs)

    def create(self, model, **values):
        return self.call(model, "create", values)

    def action(self, model, method, ids, **kwargs):
        try:
            return self.call(model, method, ids, **kwargs)
        except Fault as error:
            # Some committed actions return None, which Odoo's XML-RPC encoder rejects.
            if "cannot marshal None" not in error.faultString:
                raise
            return None

    def ref(self, xml_id):
        module, name = xml_id.split(".", 1)
        return self.get(
            "ir.model.data", [["module", "=", module], ["name", "=", name]], ["res_id"]
        )[0]["res_id"]


def report(test, **evidence):
    print(json.dumps({"test": test, **evidence}, default=str), flush=True)


def setup(admin):
    company = admin.get("res.company", [], ["currency_id"])[0]
    sar = admin.get(
        "res.currency", [["name", "=", "SAR"]], ["name"], context={"active_test": False}
    )[0]["id"]
    sa = admin.ref("base.sa")
    if company["currency_id"][0] != sar:
        try:
            admin.call("account.chart.template", "try_loading", [], "sa", company["id"])
        except Fault as error:
            if "cannot marshal None" not in error.faultString:
                raise
    report("configuration", chart="sa")
    company = admin.get("res.company", [["id", "=", company["id"]]], ["currency_id"])[0]
    assert company["currency_id"][0] == sar
    warehouse = admin.get("stock.warehouse", [["company_id", "=", company["id"]]], ["lot_stock_id"])[0]
    models = ["sale.order", "sale.order.line", "product.product", "stock.picking",
              "stock.move", "stock.quant", "account.move", "account.move.line", "account.payment"]
    groups = admin.get("res.groups", [["name", "=", "EXP-L01-001 Reader"]], ["id"])
    if groups:
        group = groups[0]["id"]
    else:
        group = admin.create("res.groups", name="EXP-L01-001 Reader")
        for model in models:
            model_id = admin.get("ir.model", [["model", "=", model]], ["id"])[0]["id"]
            admin.create("ir.model.access", name=f"Experiment read {model}", model_id=model_id,
                         group_id=group, perm_read=True)
    fields = admin.call("res.users", "fields_get", ["group_ids", "groups_id"])
    group_field = "group_ids" if "group_ids" in fields else "groups_id"
    internal = admin.ref("base.group_user")
    writer_groups = [admin.ref(name) for name in (
        "sales_team.group_sale_manager", "stock.group_stock_manager",
        "account.group_account_manager", "purchase.group_purchase_manager",
        "product.group_product_manager",
    )]
    identities = []
    for login, groups in (("exp-writer", [internal, *writer_groups]), ("exp-reader", [internal, group])):
        password = secrets.token_urlsafe(24)
        users = admin.get("res.users", [["login", "=", login]], ["id"])
        values = dict(name=login, login=login, password=password,
                      email=f"{login}@example.invalid", **{group_field: [[6, 0, groups]]})
        if users:
            admin.call("res.users", "write", [users[0]["id"]], values)
        else:
            admin.create("res.users", **values)
        identities.append(Odoo(login, password))
    return company, sa, warehouse, models, identities


def run():
    admin = Odoo("admin", os.environ["ODOO_SPIKE_ADMIN_PASSWORD"])
    company, country, warehouse, models, (writer, reader) = setup(admin)
    key = "EXP-L01-001"
    location = warehouse["lot_stock_id"][0]
    reference = f"{key}-O2C"
    existing = writer.get("sale.order", [["client_order_ref", "=", reference]],
                          ["partner_id", "order_line", "state", "invoice_ids"])
    if existing:
        prior = existing[0]
        customer = prior["partner_id"][0]
        product = writer.call("sale.order.line", "read", prior["order_line"], ["product_id"])[0]["product_id"][0]
    else:
        customer = writer.create("res.partner", name="Synthetic Customer", country_id=country)
        category = admin.create("product.category", name="Experiment FIFO", property_cost_method="fifo")
        product = writer.create("product.product", name="Synthetic Item", default_code=f"{key}-ITEM",
                                type="consu", is_storable=True, list_price=100,
                                standard_price=40, categ_id=category, taxes_id=[[6, 0, []]])
        quant = writer.create("stock.quant", product_id=product, location_id=location,
                              inventory_quantity=100)
        writer.action("stock.quant", "action_apply_inventory", [quant])
        opening = writer.call("stock.quant", "read", [quant], ["quantity"])[0]
        assert opening["quantity"] == 100

    def order(reference):
        return writer.create(
            "sale.order", partner_id=customer, warehouse_id=warehouse["id"],
            client_order_ref=reference,
            order_line=[[0, 0, {"product_id": product, "product_uom_qty": 10,
                                "price_unit": 100, "tax_ids": [[6, 0, []]]}]],
        )

    sale = existing[0]["id"] if existing else order(reference)
    write_probe = order(f"{key}-ACL")
    writer.call("sale.order", "write", [write_probe], {"note": "Writer permission probe"})
    denied = False
    try:
        reader.call("sale.order", "write", [write_probe], {"client_order_ref": "deny-probe"})
    except Fault as error:
        denied = "AccessError" in error.faultString or "not allowed" in error.faultString
    row = reader.get("sale.order", [["id", "=", write_probe]], ["client_order_ref"])[0]
    assert denied and row["client_order_ref"] == f"{key}-ACL"
    writer.call("sale.order", "unlink", [write_probe])
    report("T02", allowed_read=True, ordinary_write_denied=denied, unchanged=True)

    metadata = {}
    for model in models:
        fields = reader.call(model, "fields_get", attributes=["type", "relation", "required"])
        metadata[model] = fields
    report("T03", metadata=metadata)

    if not existing or existing[0]["state"] == "draft":
        writer.action("sale.order", "action_confirm", [sale])
    picking = writer.get("stock.picking", [["sale_id", "=", sale]], ["move_ids", "state"])[0]
    if picking["state"] != "done":
        writer.action("stock.picking", "action_assign", [picking["id"]])
        for move in picking["move_ids"]:
            writer.call("stock.move", "write", [move], {"quantity": 10, "picked": True})
        writer.action("stock.picking", "button_validate", [picking["id"]])
    assert writer.get("stock.picking", [["id", "=", picking["id"]]], ["state"])[0]["state"] == "done"
    context = {"active_model": "sale.order", "active_ids": [sale], "active_id": sale}
    if not existing or not existing[0]["invoice_ids"]:
        w = writer.call("sale.advance.payment.inv", "create", {"advance_payment_method": "delivered"},
                        context=context)
        writer.action("sale.advance.payment.inv", "create_invoices", [w], context=context)
    invoice_id = writer.get("sale.order", [["id", "=", sale]], ["invoice_ids"])[0]["invoice_ids"][0]
    before = writer.call("account.move", "read", [invoice_id], ["state", "amount_residual"])[0]
    if before["state"] == "draft":
        writer.action("account.move", "action_post", [invoice_id])
    ctx = {"active_model": "account.move", "active_ids": [invoice_id], "active_id": invoice_id}
    if before["state"] == "draft" or before["amount_residual"]:
        payment_wizard = writer.call("account.payment.register", "create", {}, context=ctx)
        writer.action("account.payment.register", "action_create_payments", [payment_wizard], context=ctx)
    invoice = reader.get("account.move", [["id", "=", invoice_id]],
                         ["amount_total", "amount_residual", "payment_state", "currency_id"])[0]
    quants = reader.get("stock.quant", [["product_id", "=", product], ["location_id", "=", location]],
                        ["quantity"])
    closing = sum(q["quantity"] for q in quants)
    payment_rows = writer.get("account.payment", [["partner_id", "=", customer]],
                              ["amount", "state", "move_id"])
    journals = [invoice_id] + [row["move_id"][0] for row in payment_rows if row["move_id"]]
    journal_lines = reader.get("account.move.line", [["move_id", "in", journals]],
                               ["move_id", "debit", "credit"])
    balances = {
        journal: sum(row["debit"] - row["credit"] for row in journal_lines
                     if row["move_id"][0] == journal)
        for journal in journals
    }
    report("T04", opening_quantity=100, opening_cost=40, closing_quantity=closing,
           invoice=invoice, picking=picking["id"], payments=payment_rows, journal_balances=balances)
    assert closing == 90 and invoice["amount_total"] == 1000 and invoice["amount_residual"] == 0
    assert len(journals) > 1 and all(abs(balance) < 0.01 for balance in balances.values())

    domain = [["client_order_ref", "=like", f"{key}-%"]]
    order_fields = ["client_order_ref", "state", "note", "write_date", "invoice_ids", "picking_ids"]
    by_id = "id asc"
    disposable = order(f"{key}-DELETE")
    expected_count = reader.call("sale.order", "search_count", domain)
    rows = [
        row
        for offset in range(expected_count)
        for row in reader.get("sale.order", domain, order_fields, offset=offset, limit=1, order=by_id)
    ]
    assert len({row["id"] for row in rows}) == expected_count
    report("T05", expected_count=expected_count, page_size=1, rows=rows,
           source="Odoo mizan_spike sale.order via XML-RPC")

    original_ids = {row["id"] for row in rows}
    watermark = max(row["write_date"] for row in rows)
    incremental = order(f"{key}-NEW")
    cancel = order(f"{key}-CANCEL")
    writer.call("sale.order", "write", [incremental], {"note": "Synthetic draft revision"})
    writer.call("sale.order", "action_cancel", [cancel])
    writer.call("sale.order", "unlink", [disposable])
    changed_domain = [*domain, ["write_date", ">=", watermark]]
    first_page = reader.get("sale.order", changed_domain, order_fields, limit=1, order=by_id)
    resumed = reader.get("sale.order", changed_domain, order_fields, offset=len(first_page), order=by_id)
    replay = reader.get("sale.order", changed_domain, order_fields, order=by_id)
    merged = {row["id"]: row for row in [*first_page, *resumed, *replay]}
    final = {row["id"]: row for row in reader.get("sale.order", domain, order_fields, order=by_id)}
    deleted = original_ids - final.keys()
    assert first_page + resumed == replay and set(merged) == {row["id"] for row in replay}
    assert {incremental, cancel} <= merged.keys() and deleted == {disposable}
    assert final[cancel]["state"] == "cancel" and "Synthetic draft revision" in final[incremental]["note"]
    report("T06", watermark=watermark, replayed_ids=sorted(merged), deleted=sorted(deleted),
           final=list(final.values()), durable_checkpoint_tested=False,
           deletion_detection="complete in-scope snapshot comparison",
           limitation="Offset resume above uses a stable query with writes paused. Concurrent mutation was untested.")


if __name__ == "__main__":
    run()
