import re

from support import ShopTest


def table(text):
    """Rows of a table of the shop: columns are two spaces apart or more."""
    return [re.split(r" {2,}", line.rstrip()) for line in text.splitlines() if line.strip()]


class ReportTest(ShopTest):
    def sales(self):
        self.product("MUG-01", "5", name="Big mug")
        self.product("BOOK-01", "12", name="Book", tax="reduced")
        self.product("PEN-01", "1", name="Pen", tax="zero")
        customer = self.customer()
        first = self.order(customer, ("MUG-01", 2), ("BOOK-01", 1), today="2026-03-01")
        self.order(customer, ("MUG-01", 1), ("PEN-01", 5), today="2026-03-05")
        cancelled = self.order(customer, ("BOOK-01", 9), today="2026-03-05")
        self.ok("order", "cancel", cancelled)
        return first


class ProductReportTest(ReportTest):
    HEADER = ["sku", "name", "units", "returned", "goods"]

    def test_rows_best_sellers_first(self):
        self.sales()
        self.assertEqual(
            table(self.ok("report", "products")),
            [
                self.HEADER,
                ["PEN-01", "Pen", "5", "0", "5.00 EUR"],
                ["MUG-01", "Big mug", "3", "0", "15.00 EUR"],
                ["BOOK-01", "Book", "1", "0", "12.00 EUR"],
            ],
        )

    def test_ties_are_broken_by_sku(self):
        self.product("ZED-01", "1")
        self.product("ABC-01", "1")
        self.order(self.customer(), ("ZED-01", 2), ("ABC-01", 2))
        self.assertEqual(
            [row[0] for row in table(self.ok("report", "products"))[1:]], ["ABC-01", "ZED-01"]
        )

    def test_only_approved_returns_count(self):
        first = self.sales()
        self.ok("order", "ship", first)
        self.ok("return", "request", first, "MUG-01", "1")
        self.ok("return", "request", first, "BOOK-01", "1")
        self.ok("return", "approve", "R-0001")
        by_sku = {row[0]: row for row in table(self.ok("report", "products"))[1:]}
        self.assertEqual(by_sku["MUG-01"][2:], ["3", "1", "15.00 EUR"])
        self.assertEqual(by_sku["BOOK-01"][3], "0")

    def test_a_later_return_counts_in_the_period_of_the_order(self):
        first = self.sales()
        self.ok("order", "ship", first)
        self.ok("return", "request", first, "MUG-01", "2", today="2026-04-01")
        self.ok("return", "approve", "R-0001")
        rows = table(self.ok("report", "products", "--until", "2026-03-01"))
        self.assertEqual(rows[1], ["MUG-01", "Big mug", "2", "2", "10.00 EUR"])

    def test_period_includes_its_days(self):
        self.sales()
        rows = table(
            self.ok("report", "products", "--since", "2026-03-05", "--until", "2026-03-05")
        )
        self.assertEqual([row[0] for row in rows[1:]], ["PEN-01", "MUG-01"])

    def test_limit(self):
        self.sales()
        rows = table(self.ok("report", "products", "--limit", "2"))
        self.assertEqual([row[0] for row in rows[1:]], ["PEN-01", "MUG-01"])

    def test_limit_must_be_positive(self):
        self.ok("report", "products", "--limit", "1")
        self.assertNotEqual(self.shop("report", "products", "--limit", "0")[0], 0)

    def test_nothing_sold(self):
        self.assertEqual(table(self.ok("report", "products")), [self.HEADER])

    def test_clerks_may_read_it(self):
        self.ok("report", "products", role="clerk")

    def test_bad_day(self):
        self.ok("report", "products")
        code, _, err = self.shop("report", "products", "--since", "2026-02-30")
        self.assertEqual(code, 1)
        self.assertIn("error: ", err)


class TaxReportTest(ReportTest):
    HEADER = ["rate", "base", "tax"]

    def test_rates_with_shipping(self):
        self.sales()
        # Two parcels at 4.90, taxed 0.98 each, at the standard rate.
        self.assertEqual(
            table(self.ok("report", "taxes")),
            [
                self.HEADER,
                ["0%", "5.00 EUR", "0.00 EUR"],
                ["5.5%", "12.00 EUR", "0.66 EUR"],
                ["20%", "24.80 EUR", "4.96 EUR"],
                ["total", "41.80 EUR", "5.62 EUR"],
            ],
        )

    def test_tax_is_summed_not_recomputed(self):
        self.product("PIN-01", "0.03")
        customer = self.customer()
        self.order(customer, ("PIN-01", 1))
        self.order(customer, ("PIN-01", 1))
        rows = table(self.ok("report", "taxes"))
        # 0.06 of goods and 9.80 of shipping: 0.01 + 0.01 + 0.98 + 0.98.
        self.assertEqual(rows[1], ["20%", "9.86 EUR", "1.98 EUR"])

    def test_free_shipping_adds_no_base(self):
        self.product("LAMP-01", "40", tax="reduced")
        self.order(self.customer(), ("LAMP-01", 2))
        self.assertEqual(
            table(self.ok("report", "taxes")),
            [
                self.HEADER,
                ["5.5%", "80.00 EUR", "4.40 EUR"],
                ["total", "80.00 EUR", "4.40 EUR"],
            ],
        )

    def test_period(self):
        self.sales()
        rows = table(self.ok("report", "taxes", "--until", "2026-03-01"))
        self.assertEqual(rows[-1], ["total", "26.90 EUR", "3.64 EUR"])

    def test_nothing_sold(self):
        self.assertEqual(
            table(self.ok("report", "taxes")),
            [self.HEADER, ["total", "0.00 EUR", "0.00 EUR"]],
        )

    def test_clerks_may_read_it(self):
        self.ok("report", "taxes", role="clerk")
