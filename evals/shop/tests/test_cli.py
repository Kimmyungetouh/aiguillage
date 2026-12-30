import os

from shop import access
from shop.registry import COMMANDS

from .helpers import ShopCase


class CommandTest(ShopCase):
    def test_from_product_to_receipt(self):
        steps = [
            ("product", "add", "--sku", "mug-01", "--name", "Mug", "--price", "5"),
            ("stock", "receive", "MUG-01", "5"),
            ("customer", "add", "--name", "Ada", "--email", "a@example.org", "--country", "FR"),
            ("cart", "new", "C-0001"),
            ("cart", "add", "K-0001", "MUG-01", "2"),
            ("cart", "checkout", "K-0001"),
        ]
        for step in steps:
            code, out, err = self.run_cli(*step)
            self.assertEqual(code, 0, err)
        self.assertIn("order O-0001 placed", out)
        self.assertIn("goods: 10.00 EUR", self.run_cli("order", "show", "O-0001")[1])
        self.assertIn("Receipt O-0001", self.run_cli("order", "receipt", "O-0001")[1])

    def test_error_is_printed_without_traceback(self):
        code, out, err = self.run_cli("order", "show", "O-0009")
        self.assertEqual((code, out, err), (1, "", "error: order not found: O-0009\n"))

    def test_export_to_a_file(self):
        path = os.path.join(self.data, "orders.csv")
        code, out, _ = self.run_cli("export", "orders", "--out", path)
        self.assertEqual(code, 0)
        with open(path, encoding="utf-8") as handle:
            self.assertTrue(handle.read().startswith("id,date,"))


class AccessTest(ShopCase):
    def test_a_clerk_cannot_change_prices(self):
        code, _, err = self.run_cli("product", "price", "MUG-01", "1", role="clerk")
        self.assertEqual(code, 3)
        self.assertIn("role clerk may not run product.price", err)

    def test_a_clerk_can_read_the_catalogue(self):
        self.assertEqual(self.run_cli("product", "list", role="clerk")[0], 0)

    def test_every_command_has_a_permission(self):
        for group, action in COMMANDS:
            self.assertIn("{}.{}".format(group, action), access.PERMISSIONS)
