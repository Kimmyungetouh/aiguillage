"""One walk through each command group, as a person at the counter would."""

from .helpers import ShopCase


class CatalogueCommandTest(ShopCase):
    def test_price_and_retire(self):
        self.stocked()
        self.assertIn("MUG-01 now costs 6.50 EUR", self.run_cli("product", "price", "MUG-01", "6.5")[1])
        self.assertIn("MUG-01 retired", self.run_cli("product", "retire", "MUG-01")[1])
        listing = self.run_cli("product", "list")[1]
        self.assertRegex(listing, r"MUG-01\s+Mug\s+6\.50 EUR\s+standard\s+no")

    def test_stock_levels(self):
        self.order(self.stocked(), ("MUG-01", 3))
        out = self.run_cli("stock", "show")[1]
        self.assertRegex(out, r"MUG-01\s+10\s+3\s+7")

    def test_bad_price(self):
        self.stocked()
        code, _, err = self.run_cli("product", "price", "MUG-01", "cheap")
        self.assertEqual(code, 1)
        self.assertIn("invalid price", err)


class CartCommandTest(ShopCase):
    def test_add_and_remove(self):
        self.stocked()
        self.run_cli("cart", "new", "C-0001")
        self.run_cli("cart", "add", "K-0001", "MUG-01", "1")
        self.assertIn("2 line(s)", self.run_cli("cart", "add", "K-0001", "BOOK-01", "1")[1])
        self.assertIn("1 line(s)", self.run_cli("cart", "remove", "K-0001", "MUG-01")[1])
        code, _, err = self.run_cli("cart", "remove", "K-0001", "MUG-01")
        self.assertEqual(code, 1)
        self.assertIn("cart line not found", err)

    def test_customers(self):
        self.stocked()
        self.assertRegex(self.run_cli("customer", "list")[1], r"C-0001\s+Ada Martin\s+ada@")


class OrderCommandTest(ShopCase):
    def test_return_of_a_shipped_order(self):
        self.order(self.stocked(), ("BOOK-01", 2))
        self.assertIn("shipped", self.run_cli("order", "ship", "O-0001")[1])
        code, out, err = self.run_cli("return", "request", "O-0001", "BOOK-01", "1", role="clerk")
        self.assertEqual(code, 0, err)
        self.assertIn("refund 12.66 EUR", out)
        self.assertIn("approved", self.run_cli("return", "approve", "R-0001")[1])

    def test_reject_a_return(self):
        self.order(self.stocked(), ("MUG-01", 1))
        self.run_cli("order", "ship", "O-0001")
        self.run_cli("return", "request", "O-0001", "MUG-01", "1")
        self.assertIn("return R-0001 rejected", self.run_cli("return", "reject", "R-0001")[1])
        # A rejected return leaves the unit returnable.
        self.assertEqual(self.run_cli("return", "request", "O-0001", "MUG-01", "1")[0], 0)

    def test_sales_report(self):
        self.order(self.stocked(), ("LAMP-01", 2))
        out = self.run_cli("report", "sales")[1]
        self.assertRegex(out, r"2026-03-02\s+1\s+60\.00 EUR\s+12\.00 EUR\s+72\.00 EUR")
        self.assertRegex(out, r"total\s+1\s+60\.00 EUR")

    def test_clerk_cannot_cancel(self):
        self.order(self.stocked(), ("MUG-01", 1))
        code, _, err = self.run_cli("order", "cancel", "O-0001", role="clerk")
        self.assertEqual(code, 3)
        self.assertIn("order.cancel", err)
