from shop import export, receipts, reports
from shop.tables import table

from .helpers import ShopCase


class ReceiptTest(ShopCase):
    def test_receipt(self):
        customer = self.stocked()
        order = self.order(customer, ("MUG-01", 2), ("BOOK-01", 1))
        text = receipts.render(order, customer)
        self.assertIn("Receipt O-0001", text)
        self.assertRegex(text, r"(?m)^Subtotal\s+22\.00 EUR$")
        self.assertRegex(text, r"(?m)^Tax 5\.5%\s+0\.66 EUR$")
        self.assertRegex(text, r"(?m)^Tax 20%\s+3\.78 EUR$")
        self.assertRegex(text, r"(?m)^Total\s+35\.34 EUR$")
        self.assertTrue(all(len(line) <= receipts.WIDTH for line in text.splitlines()))


class ExportTest(ShopCase):
    def test_orders_csv(self):
        self.order(self.stocked(), ("MUG-01", 1))
        self.assertEqual(
            export.orders_csv(self.shop.orders.list()),
            "id,date,customer_id,status,goods,shipping,tax,total\n"
            "O-0001,2026-03-02,C-0001,placed,5.00,4.90,1.98,11.88\n",
        )

    def test_no_order(self):
        self.assertEqual(export.orders_csv([]).count("\n"), 1)


class ReportTest(ShopCase):
    def test_sales_by_day_ignores_cancelled_orders(self):
        customer = self.stocked()
        self.order(customer, ("MUG-01", 1))
        cancelled = self.order(customer, ("LAMP-01", 1))
        self.shop.orders.cancel(cancelled.id)
        days = reports.sales_by_day(self.shop.orders.list())
        self.assertEqual([(day["orders"], day["goods"]) for day in days], [(1, 500)])
        self.assertEqual(reports.totals(days)["total"], 1188)

    def test_period(self):
        self.order(self.stocked(), ("MUG-01", 1))
        self.assertEqual(self.shop.orders.list(since="2026-03-03"), [])
        self.assertEqual(len(self.shop.orders.list(until="2026-03-02")), 1)

    def test_table(self):
        self.assertEqual(table(["a", "bb"], [["xxx", 1]]), "a    bb\nxxx  1")
