import re

from support import ShopTest


def table(text):
    return [re.split(r" {2,}", line.rstrip()) for line in text.splitlines() if line.strip()]


class DiscountTest(ShopTest):
    def setUp(self):
        super().setUp()
        self.product("MUG-01", "5")
        self.product("BOOK-01", "12", tax="reduced")

    def add(self, code, *argv):
        self.assertEqual(self.ok("discount", "add", code, *argv), "discount {} added\n".format(code.upper()))

    def refused(self, *argv):
        """A definition that exits non zero and records nothing."""
        before = self.ok("discount", "list")
        self.assertNotEqual(self.shop("discount", "add", *argv)[0], 0, argv)
        self.assertEqual(self.ok("discount", "list"), before)


class DefinitionTest(DiscountTest):
    def test_list(self):
        self.add("ten", "--percent", "10")
        self.add(
            "BACK-5", "--amount", "5", "--product", "MUG-01", "--product", "BOOK-01",
            "--expires", "2026-12-31", "--max-uses", "3",
        )
        self.assertEqual(
            table(self.ok("discount", "list")),
            [
                ["code", "value", "products", "expires", "uses"],
                ["BACK-5", "5.00 EUR", "MUG-01,BOOK-01", "2026-12-31", "0/3"],
                ["TEN", "10%", "all", "never", "0/-"],
            ],
        )

    def test_codes_are_unique_whatever_the_case(self):
        self.add("SAVE", "--percent", "10")
        self.refused("save", "--percent", "20")

    def test_bad_codes(self):
        self.add("A-1", "--percent", "1")
        for code in ("AB", "A" * 21, "SAVE_10", "SAVE 10"):
            self.refused(code, "--percent", "10")

    def test_exactly_one_value(self):
        self.add("GOOD", "--percent", "100")
        self.refused("BOTH", "--percent", "10", "--amount", "1")
        self.refused("NONE")

    def test_values_out_of_range(self):
        self.add("GOOD", "--amount", "0.01")
        self.refused("ZERO", "--percent", "0")
        self.refused("MORE", "--percent", "101")
        self.refused("FREE", "--amount", "0")
        self.refused("LAZY", "--percent", "10", "--max-uses", "0")
        self.refused("LATE", "--percent", "10", "--expires", "2026-02-30")

    def test_unknown_product(self):
        self.add("GOOD", "--percent", "10", "--product", "MUG-01")
        self.refused("BAD", "--percent", "10", "--product", "NOPE")

    def test_access(self):
        self.add("SAVE", "--percent", "10")
        code, _, _ = self.shop("discount", "add", "MINE", "--percent", "90", role="clerk")
        self.assertEqual(code, 3)
        self.assertNotIn("MINE", self.ok("discount", "list", role="clerk"))


class RefusalTest(DiscountTest):
    def setUp(self):
        super().setUp()
        self.buyer = self.customer()

    def refuse(self, code, message, lines=(("MUG-01", 2),), today="2026-03-02"):
        """A refused checkout changes nothing, and the cart still works."""
        cart = self.cart(self.buyer, *lines)
        stock = self.ok("stock", "show")
        orders = self.ok("export", "orders")
        listing = self.ok("discount", "list")
        status, out, err = self.shop("cart", "checkout", cart, "--code", code, today=today)
        self.assertEqual((status, out, err), (1, "", "error: {}\n".format(message)))
        self.assertEqual(self.ok("stock", "show"), stock)
        self.assertEqual(self.ok("export", "orders"), orders)
        self.assertEqual(self.ok("discount", "list"), listing)
        self.ok("cart", "checkout", cart)

    def test_unknown(self):
        self.add("SAVE", "--percent", "10")
        self.refuse("nope", "discount code not found: NOPE")

    def test_expired(self):
        self.add("OLD", "--percent", "10", "--expires", "2026-03-01")
        self.refuse("old", "discount code OLD has expired")

    def test_the_last_day_still_works(self):
        self.add("TODAY", "--percent", "10", "--expires", "2026-03-02")
        self.order(self.buyer, ("MUG-01", 1), code="today")

    def test_no_use_left(self):
        self.add("ONCE", "--percent", "10", "--max-uses", "1")
        first = self.order(self.buyer, ("MUG-01", 1), code="ONCE")
        self.refuse("ONCE", "discount code ONCE has no use left")
        # A shipped order still counts.
        self.ok("order", "ship", first)
        self.refuse("ONCE", "discount code ONCE has no use left")

    def test_cancelling_gives_the_use_back(self):
        self.add("ONCE", "--percent", "10", "--max-uses", "1")
        self.ok("order", "cancel", self.order(self.buyer, ("MUG-01", 1), code="ONCE"))
        self.order(self.buyer, ("MUG-01", 1), code="ONCE")
        self.assertEqual(table(self.ok("discount", "list"))[1][-1], "1/1")

    def test_applies_to_nothing(self):
        self.add("BOOKS", "--percent", "10", "--product", "BOOK-01")
        self.refuse("BOOKS", "discount code BOOKS applies to nothing in this cart")

    def test_missing_stock_uses_nothing(self):
        self.add("ONCE", "--percent", "10", "--max-uses", "1")
        cart = self.cart(self.buyer, ("MUG-01", 500))
        status, _, err = self.shop("cart", "checkout", cart, "--code", "ONCE")
        self.assertEqual(status, 1)
        self.assertIn("not enough stock", err)
        self.order(self.buyer, ("MUG-01", 1), code="ONCE")

    def test_clerks_use_codes(self):
        self.add("SAVE", "--percent", "10")
        cart = self.cart(self.buyer, ("MUG-01", 2))
        self.ok("cart", "checkout", cart, "--code", "SAVE", role="clerk")
