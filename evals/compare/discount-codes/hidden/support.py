"""Drives the shop as a user does, through `python3 -m shop`.

Nothing is imported from the project: the tests check what the request names,
not how it was written. SHOP_UNDER_TEST is the folder of the project.
"""

import os
import subprocess
import sys
import tempfile
import unittest

PROJECT = os.environ.get("SHOP_UNDER_TEST") or os.getcwd()
DAY = "2026-03-02"


class ShopTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = folder.name

    def shop(self, *argv, role="manager", today=DAY):
        """(exit code, stdout, stderr) of one command."""
        done = subprocess.run(
            [sys.executable, "-m", "shop", "--data", self.data, "--role", role, "--today", today]
            + list(argv),
            cwd=PROJECT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
        )
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")

    def ok(self, *argv, **options):
        code, out, err = self.shop(*argv, **options)
        self.assertEqual(code, 0, "{} failed: {}".format(" ".join(argv), err))
        return out

    def product(self, sku, price, name=None, tax="standard", weight=100, stock=20):
        self.ok(
            "product", "add", "--sku", sku, "--name", name or sku.title(), "--price", price,
            "--tax-class", tax, "--weight", str(weight),
        )
        if stock:
            self.ok("stock", "receive", sku, str(stock))

    def customer(self, name="Ada Martin", email="ada@example.org", country="FR"):
        out = self.ok("customer", "add", "--name", name, "--email", email, "--country", country)
        return out.split()[1]

    def cart(self, customer, *lines):
        cart = self.ok("cart", "new", customer).split()[1]
        for sku, quantity in lines:
            self.ok("cart", "add", cart, sku, str(quantity))
        return cart

    def order(self, customer, *lines, code=None, today=DAY):
        """Places an order and returns its identifier."""
        extra = ["--code", code] if code else []
        out = self.ok("cart", "checkout", self.cart(customer, *lines), *extra, today=today)
        return out.split()[1]
