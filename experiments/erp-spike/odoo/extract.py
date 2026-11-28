"""Read the complete scoped Odoo fixture one row per page."""

import json
import os

from scenario import Odoo


def main():
    reader = Odoo("exp-reader", os.environ["ODOO_SPIKE_READER_PASSWORD"])
    sale = reader.get("sale.order", [["client_order_ref", "=", "EXP-L01-001-O2C"]],
                      ["order_line", "picking_ids", "invoice_ids"])[0]
    order_line = reader.call("sale.order.line", "read", sale["order_line"], ["product_id"])[0]
    item_id = order_line["product_id"][0]
    order_scope = [["client_order_ref", "=like", "EXP-L01-001-%"]]
    order_ids = reader.call("sale.order", "search", order_scope)
    payment_domain = [["partner_id", "=", reader.call(
        "account.move", "read", sale["invoice_ids"], ["partner_id"]
    )[0]["partner_id"][0]]]
    payments = reader.get("account.payment", payment_domain, ["move_id"])
    journal_ids = sale["invoice_ids"] + [row["move_id"][0] for row in payments if row["move_id"]]
    scopes = {
        "sale.order": (order_scope,
                       ["client_order_ref", "state", "order_line", "picking_ids", "invoice_ids"]),
        "sale.order.line": ([["order_id", "in", order_ids]], ["order_id", "product_id", "product_uom_qty"]),
        "product.product": ([["id", "=", item_id]], ["default_code", "display_name"]),
        "stock.picking": ([["id", "in", sale["picking_ids"]]], ["sale_id", "move_ids", "state"]),
        "stock.move": ([["product_id", "=", item_id]], ["product_id", "picking_id", "quantity", "state"]),
        "stock.quant": ([["product_id", "=", item_id]], ["product_id", "location_id", "quantity"]),
        "account.move": ([["id", "in", journal_ids]], ["move_type", "state", "line_ids", "amount_total"]),
        "account.move.line": ([["move_id", "in", journal_ids]], ["move_id", "account_id", "debit", "credit"]),
        "account.payment": (payment_domain, ["partner_id", "move_id", "amount", "state"]),
    }
    extracts = {}
    for model, (domain, fields) in scopes.items():
        count = reader.call(model, "search_count", domain)
        rows = [row for offset in range(count)
                for row in reader.get(model, domain, fields + ["write_date"],
                                      offset=offset, limit=1, order="id asc")]
        assert count and len({row["id"] for row in rows}) == count
        assert not reader.get(model, domain, ["id"], offset=count, limit=1, order="id asc")
        extracts[model] = {"expected_count": count, "records": rows}
    print(json.dumps({"source": "Odoo mizan_spike XML-RPC", "page_size": 1, "extracts": extracts}, indent=2))


if __name__ == "__main__":
    main()
