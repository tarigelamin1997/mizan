"""Recover a saved reader checkpoint from a separate process."""

import argparse
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).parent / "odoo"))
from scenario import Odoo


def odoo_page(watermark, offset, limit):
    reader = Odoo("exp-reader", os.environ["ODOO_SPIKE_READER_PASSWORD"])
    return reader.get(
        "sale.order", [["client_order_ref", "=like", "EXP-L01-001-%"],
                       ["write_date", ">=", watermark]],
        ["client_order_ref", "state", "write_date"], offset=offset, limit=limit, order="id asc",
    )


def erpnext_page(watermark, offset, limit):
    query = urlencode(dict(
        filters=json.dumps({"po_no": ["like", "EXP-L01-001-%"], "modified": [">=", watermark]}),
        fields=json.dumps(["name", "po_no", "docstatus", "modified"]),
        order_by="name asc", limit_start=offset, limit_page_length=limit,
    ))
    request = Request(f"http://127.0.0.1:18080/api/resource/Sales%20Order?{query}",
                      headers={"Authorization": f"token {os.environ['ERP_SPIKE_READER_TOKEN']}"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)["data"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", choices=("odoo", "erpnext"))
    parser.add_argument("stage", choices=("capture", "resume"))
    parser.add_argument("state_file", type=Path)
    parser.add_argument("--watermark")
    args = parser.parse_args()
    scan = odoo_page if args.candidate == "odoo" else erpnext_page
    key = "id" if args.candidate == "odoo" else "name"
    if args.stage == "capture":
        first = scan(args.watermark, 0, 1)
        assert len(first) == 1
        checkpoint = dict(candidate=args.candidate, watermark=args.watermark, rows=first, offset=1)
        args.state_file.write_text(json.dumps(checkpoint), encoding="utf-8")
        return

    checkpoint = json.loads(args.state_file.read_text(encoding="utf-8"))
    assert checkpoint["candidate"] == args.candidate
    watermark = checkpoint["watermark"]
    after = scan(watermark, checkpoint["offset"], 20)
    replay = scan(watermark, 0, 20)
    recovered = checkpoint["rows"] + after
    by_id = {row[key]: row for row in recovered + replay}
    assert after and recovered == replay and len(by_id) == len(replay)
    print(json.dumps({
        "candidate": args.candidate, "watermark": watermark,
        "checkpoint_offset": checkpoint["offset"], "resumed_rows": after,
        "recovered_ids": list(by_id), "replay_matched": True,
        "scope": "stable filtered query with no writes between reader processes",
    }, indent=2))


if __name__ == "__main__":
    main()
