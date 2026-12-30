"""Orders written by the shop as it was before the codes."""

import json
import os

from support import ShopTest

LINE = {
    "product_id": "P-0001",
    "sku": "MUG-01",
    "name": "Mug",
    "quantity": 2,
    "unit_price_cents": 500,
    "tax_rate_bp": 2000,
    "net_cents": 1000,
    "tax_cents": 200,
}
FILES = {
    "products": {
        "P-0001": {
            "id": "P-0001", "sku": "MUG-01", "name": "Mug", "price_cents": 500,
            "tax_class": "standard", "weight_grams": 300, "active": True,
        }
    },
    "customers": {
        "C-0001": {"id": "C-0001", "name": "Ada Martin", "email": "ada@example.org", "country": "FR"}
    },
    "stock": {"P-0001": {"id": "P-0001", "on_hand": 8, "reserved": 0}},
    "orders": {
        "O-0001": {
            "id": "O-0001", "customer_id": "C-0001", "created_on": "2026-02-10", "status": "shipped",
            "lines": [LINE], "goods_cents": 1000, "shipping_cents": 490, "shipping_tax_cents": 98,
            "tax_cents": 298, "total_cents": 1788,
        }
    },
}


class ExistingDataTest(ShopTest):
    def setUp(self):
        super().setUp()
        for name, records in FILES.items():
            with open(os.path.join(self.data, name + ".json"), "w", encoding="utf-8") as out:
                json.dump({"next": 2, "records": records}, out)

    def test_order_show_is_unchanged(self):
        self.ok("discount", "list")
        self.assertEqual(
            self.ok("order", "show", "O-0001"),
            "order: O-0001\ncustomer: C-0001\ndate: 2026-02-10\nstatus: shipped\n"
            "line: MUG-01 x2 10.00 EUR\ngoods: 10.00 EUR\nshipping: 4.90 EUR\n"
            "tax: 2.98 EUR\ntotal: 17.88 EUR\n",
        )

    def test_receipt_and_export(self):
        self.assertNotIn("Discount", self.ok("order", "receipt", "O-0001"))
        self.assertEqual(
            self.ok("export", "orders").splitlines()[1],
            "O-0001,2026-02-10,C-0001,shipped,10.00,4.90,2.98,17.88,,0.00",
        )

    def test_return_and_report(self):
        self.ok("discount", "add", "NEW", "--percent", "50")
        self.assertIn("refund 6.00 EUR", self.ok("return", "request", "O-0001", "MUG-01", "1"))
        self.assertRegex(self.ok("report", "sales"), r"total +1 +10\.00 EUR +2\.98 EUR +17\.88 EUR")

    def test_a_new_order_can_follow(self):
        self.ok("discount", "add", "NEW", "--percent", "50")
        self.assertEqual(self.order("C-0001", ("MUG-01", 1), code="NEW"), "O-0002")
