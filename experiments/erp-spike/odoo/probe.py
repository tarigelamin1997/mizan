"""Read-only Odoo startup probe for EXP-L01-001."""

import json
import os
import time
from xmlrpc.client import ServerProxy

URL = "http://127.0.0.1:18069"
DATABASE = "mizan_spike"
MODULES = ["sale_stock", "purchase_stock", "l10n_sa"]


def probe():
    password = os.environ["ODOO_SPIKE_ADMIN_PASSWORD"]
    common = ServerProxy(f"{URL}/xmlrpc/2/common")
    models = ServerProxy(f"{URL}/xmlrpc/2/object")
    deadline = time.monotonic() + 180
    while True:
        try:
            version = common.version()
            uid = common.authenticate(DATABASE, "admin", password, {})
            if uid:
                break
        except (OSError, ConnectionError):
            pass
        if time.monotonic() >= deadline:
            raise RuntimeError("Odoo did not accept authenticated requests")
        time.sleep(2)

    def read(model, domain, fields):
        return models.execute_kw(
            DATABASE, uid, password, model, "search_read", [domain], {"fields": fields}
        )

    modules = read(
        "ir.module.module", [["name", "in", MODULES]],
        ["name", "state", "latest_version", "license"],
    )
    if {row["name"] for row in modules if row["state"] == "installed"} != set(MODULES):
        raise RuntimeError(f"Expected modules are unavailable: {modules}")
    return {
        "version": version,
        "modules": modules,
        "companies": read("res.company", [], ["name", "currency_id", "country_id"]),
    }


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2))
