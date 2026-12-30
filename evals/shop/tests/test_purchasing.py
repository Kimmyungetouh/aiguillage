from shop.errors import ConflictError, NotFoundError, ValidationError
from shop.purchasing import arrival_day

from .helpers import DAY, ShopCase


class SupplierTest(ShopCase):
    def test_name_is_unique(self):
        self.shop.suppliers.add("Potter & Co", "sales@example.org")
        with self.assertRaises(ConflictError):
            self.shop.suppliers.add("potter & co", "other@example.org")

    def test_lead_days_are_bounded(self):
        with self.assertRaises(ValidationError):
            self.shop.suppliers.add("Potter", "sales@example.org", 400)


class PurchaseTest(ShopCase):
    def purchase(self, quantity=5):
        self.stocked()
        supplier = self.shop.suppliers.add("Potter", "sales@example.org", 3)
        return self.shop.purchasing.create(supplier.id, "MUG-01", quantity, 210, DAY)

    def test_expected_day_follows_the_lead_time(self):
        self.assertEqual(self.purchase().expected_on, "2026-03-05")
        self.assertEqual(arrival_day("2026-12-30", 3), "2027-01-02")

    def test_receiving_restocks(self):
        entry = self.purchase()
        self.shop.purchasing.receive(entry.id)
        self.assertEqual(self.shop.stock.level("P-0001").on_hand, 15)
        self.assertEqual(self.shop.purchasing.spent(), 1050)
        with self.assertRaises(ConflictError):
            self.shop.purchasing.cancel(entry.id)

    def test_cancelled_purchase_never_restocks(self):
        entry = self.purchase()
        self.shop.purchasing.cancel(entry.id)
        with self.assertRaises(ConflictError):
            self.shop.purchasing.receive(entry.id)
        self.assertEqual(self.shop.stock.level("P-0001").on_hand, 10)

    def test_late_purchases(self):
        entry = self.purchase()
        self.assertEqual(self.shop.purchasing.late("2026-03-05"), [])
        self.assertEqual([e.id for e in self.shop.purchasing.late("2026-03-06")], [entry.id])

    def test_unknown_supplier(self):
        self.stocked()
        with self.assertRaises(NotFoundError):
            self.shop.purchasing.create("F-0009", "MUG-01", 1, 100, DAY)

    def test_from_the_command_line(self):
        self.stocked()
        self.run_cli("supplier", "add", "--name", "Potter", "--email", "s@example.org")
        code, out, err = self.run_cli("purchase", "create", "F-0001", "MUG-01", "4", "--cost", "2.10")
        self.assertEqual(code, 0, err)
        self.assertIn("purchase B-0001 created: MUG-01 x4 at 2.10 EUR, expected 2026-03-09", out)
        self.assertEqual(self.run_cli("purchase", "receive", "B-0001", role="clerk")[0], 0)
        self.assertIn("8.40 EUR", self.run_cli("purchase", "list")[1])
        self.assertIn("Potter", self.run_cli("supplier", "list")[1])
