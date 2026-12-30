"""A shop in a temporary folder, with a few products and a customer."""

import contextlib
import io
import tempfile
import unittest

from shop.app import Shop
from shop.cli import main

DAY = "2026-03-02"


class ShopCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = folder.name
        self.shop = Shop(self.data, DAY)

    def stocked(self):
        """MUG-01 at 5.00, BOOK-01 at 12.00 (reduced), LAMP-01 at 30.00."""
        catalog = self.shop.catalog
        for sku, name, cents, tax_class, grams in (
            ("MUG-01", "Mug", 500, "standard", 300),
            ("BOOK-01", "Book", 1200, "reduced", 500),
            ("LAMP-01", "Lamp", 3000, "standard", 2000),
        ):
            product = catalog.add(sku, name, cents, tax_class, grams)
            self.shop.stock.receive(product.id, 10)
        return self.shop.customers.add("Ada Martin", "ada@example.org", "FR")

    def order(self, customer, *lines):
        """Checks out [(sku, quantity)] for a customer."""
        cart = self.shop.carts.create(customer.id)
        for sku, quantity in lines:
            self.shop.carts.add(cart.id, sku, quantity)
        return self.shop.orders.checkout(cart.id, self.shop.today)

    def run_cli(self, *argv, role="manager"):
        """(exit code, stdout, stderr) of one command."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["--data", self.data, "--today", DAY, "--role", role] + list(argv))
        return code, out.getvalue(), err.getvalue()
