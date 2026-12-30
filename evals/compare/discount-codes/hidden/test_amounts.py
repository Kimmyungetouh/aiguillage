import csv
import io
import re

from support import ShopTest


class AmountTest(ShopTest):
    def setUp(self):
        super().setUp()
        self.buyer = self.customer()

    def row(self, order):
        """The export row of an order, by column name."""
        records = csv.DictReader(io.StringIO(self.ok("export", "orders")))
        return next(record for record in records if record["id"] == order)

    def amounts(self, order):
        row = self.row(order)
        return {key: row[key] for key in ("goods", "discount", "shipping", "tax", "total")}

    def refunds(self, order, *skus):
        """Ships the order and returns one unit of each SKU: what was paid for it."""
        self.ok("order", "ship", order)
        found = []
        for sku in skus:
            out = self.ok("return", "request", order, sku, "1")
            found.append(re.search(r"refund (\S+) EUR", out).group(1))
        return found


class PercentTest(AmountTest):
    def test_tax_comes_after_the_discount(self):
        self.product("MUG-01", "5")
        self.product("BOOK-01", "12", tax="reduced")
        self.ok("discount", "add", "TEN", "--percent", "10")
        order = self.order(self.buyer, ("MUG-01", 1), ("BOOK-01", 1), code="ten")
        self.assertEqual(
            self.amounts(order),
            {"goods": "17.00", "discount": "1.70", "shipping": "4.90", "tax": "2.47", "total": "22.67"},
        )

    def test_each_line_is_rounded_on_its_own(self):
        self.product("PIN-A", "0.05", tax="zero")
        self.product("PIN-B", "0.05", tax="zero")
        self.ok("discount", "add", "HALF", "--percent", "50")
        order = self.order(self.buyer, ("PIN-A", 1), ("PIN-B", 1), code="HALF")
        self.assertEqual(self.row(order)["discount"], "0.06")

    def test_only_the_listed_products(self):
        self.product("MUG-01", "5")
        self.product("BOOK-01", "12", tax="reduced")
        self.ok("discount", "add", "BOOKS", "--percent", "100", "--product", "BOOK-01")
        order = self.order(self.buyer, ("MUG-01", 1), ("BOOK-01", 1), code="BOOKS")
        self.assertEqual(
            self.amounts(order),
            {"goods": "17.00", "discount": "12.00", "shipping": "4.90", "tax": "1.98", "total": "11.88"},
        )


class FixedAmountTest(AmountTest):
    def test_split_in_proportion(self):
        self.product("BIG-01", "3", tax="zero")
        self.product("SMALL-01", "1", tax="zero")
        self.ok("discount", "add", "ONE", "--amount", "1")
        order = self.order(self.buyer, ("BIG-01", 1), ("SMALL-01", 1), code="ONE")
        self.assertEqual(self.refunds(order, "BIG-01", "SMALL-01"), ["2.25", "0.75"])

    def test_spare_cents_follow_the_order_of_the_cart(self):
        for sku in ("AAA-01", "BBB-01", "CCC-01"):
            self.product(sku, "1", tax="zero")
        self.ok("discount", "add", "ONE", "--amount", "1")
        order = self.order(self.buyer, ("CCC-01", 1), ("AAA-01", 1), ("BBB-01", 1), code="ONE")
        self.assertEqual(self.row(order)["discount"], "1.00")
        self.assertEqual(self.refunds(order, "CCC-01", "AAA-01", "BBB-01"), ["0.66", "0.67", "0.67"])

    def test_taken_once_whatever_the_number_of_lines(self):
        self.product("MUG-01", "5")
        self.product("BOOK-01", "12", tax="reduced")
        self.product("LAMP-01", "30")
        self.ok("discount", "add", "ONE", "--amount", "1")
        order = self.order(
            self.buyer, ("MUG-01", 1), ("BOOK-01", 1), ("LAMP-01", 1), code="ONE"
        )
        self.assertEqual(self.row(order)["discount"], "1.00")
        # Shares of 0.11, 0.26 and 0.63, each line taxed after its own.
        self.assertEqual(
            self.refunds(order, "MUG-01", "BOOK-01", "LAMP-01"), ["5.87", "12.39", "35.24"]
        )

    def test_capped_at_the_eligible_lines(self):
        self.product("MUG-01", "5")
        self.product("BOOK-01", "12", tax="reduced")
        self.ok("discount", "add", "MUGS", "--amount", "50", "--product", "MUG-01")
        order = self.order(self.buyer, ("MUG-01", 1), ("BOOK-01", 1), code="MUGS")
        row = self.amounts(order)
        self.assertEqual((row["discount"], row["tax"], row["total"]), ("5.00", "1.64", "18.54"))

    def test_never_below_zero(self):
        self.product("MUG-01", "5")
        self.ok("discount", "add", "HUGE", "--amount", "100")
        order = self.order(self.buyer, ("MUG-01", 2), code="HUGE")
        self.assertEqual(
            self.amounts(order),
            {"goods": "10.00", "discount": "10.00", "shipping": "4.90", "tax": "0.98", "total": "5.88"},
        )


class ShippingAndReturnTest(AmountTest):
    def test_free_shipping_looks_at_what_is_paid(self):
        self.product("LAMP-01", "30", weight=2000)
        self.ok("discount", "add", "TEN", "--percent", "10")
        self.assertEqual(self.row(self.order(self.buyer, ("LAMP-01", 2)))["shipping"], "0.00")
        order = self.order(self.buyer, ("LAMP-01", 2), code="TEN")
        self.assertEqual(
            self.amounts(order),
            {"goods": "60.00", "discount": "6.00", "shipping": "8.90", "tax": "12.58", "total": "75.48"},
        )

    def test_returning_everything_refunds_what_was_paid_for_the_goods(self):
        self.product("MUG-01", "3.33")
        self.ok("discount", "add", "SOME", "--amount", "1")
        order = self.order(self.buyer, ("MUG-01", 3), code="SOME")
        # 9.99 - 1.00 = 8.99, taxed 1.80: 10.79 over three units.
        refunds = self.refunds(order, "MUG-01", "MUG-01", "MUG-01")
        self.assertEqual(sum(int(value.replace(".", "")) for value in refunds), 1079)


class DisplayTest(AmountTest):
    def setUp(self):
        super().setUp()
        self.product("MUG-01", "5", name="Mug")
        self.ok("discount", "add", "SAVE10", "--percent", "10")
        self.placed = self.order(self.buyer, ("MUG-01", 5), code="save10")

    def test_order_show(self):
        lines = self.ok("order", "show", self.placed).splitlines()
        self.assertIn("line: MUG-01 x5 25.00 EUR", lines)
        goods = lines.index("goods: 25.00 EUR")
        self.assertEqual(lines[goods + 1], "discount: -2.50 EUR (SAVE10)")

    def test_receipt(self):
        lines = self.ok("order", "receipt", self.placed).splitlines()
        self.assertTrue(any(re.match(r"5 x Mug +25\.00 EUR$", line) for line in lines))
        labels = [line.split()[0] for line in lines]
        at = labels.index("Discount")
        self.assertEqual((labels[at - 1], labels[at + 1]), ("Subtotal", "Shipping"))
        self.assertRegex(lines[at], r"^Discount SAVE10 +-2\.50 EUR$")
        self.assertEqual(len(lines[at]), len(lines[at - 1]))

    def test_export_columns(self):
        self.assertEqual(
            self.ok("export", "orders").splitlines()[0],
            "id,date,customer_id,status,goods,shipping,tax,total,discount_code,discount",
        )
        self.assertEqual(self.row(self.placed)["discount_code"], "SAVE10")

    def test_without_a_code_nothing_is_shown(self):
        plain = self.order(self.buyer, ("MUG-01", 1))
        self.assertNotIn("discount", self.ok("order", "show", plain).lower())
        self.assertNotIn("discount", self.ok("order", "receipt", plain).lower())
        row = self.row(plain)
        self.assertEqual((row["discount_code"], row["discount"]), ("", "0.00"))

    def test_sales_report_counts_what_was_charged(self):
        self.assertRegex(
            self.ok("report", "sales"), r"total +1 +22\.50 EUR +5\.48 EUR +32\.88 EUR"
        )
