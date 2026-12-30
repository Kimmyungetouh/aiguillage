import csv
import io
import json
import os
import re

from support import DAY, ShopTest

PRODUCT_COLUMNS = ["id", "sku", "name", "price", "tax_class", "weight_grams", "active"]
CUSTOMER_COLUMNS = ["id", "name", "email", "country"]
RETURN_COLUMNS = ["id", "order_id", "date", "status", "units", "refund"]
ORDER_COLUMNS = ["id", "date", "customer_id", "status", "goods", "shipping", "tax", "total"]


def rows(text):
    return list(csv.reader(io.StringIO(text)))


def cells(line):
    """The cells of a Markdown row, split on the pipes that are not escaped."""
    assert line.startswith("| ") and line.endswith(" |"), line
    return re.split(r" (?<!\\)\| ", line[2:-2])


class ExportTest(ShopTest):
    def catalogue(self):
        self.product("MUG-01", "5", name="Mug, large", weight=300)
        self.product("BOOK-01", "12.5", name="Book | paperback", tax="reduced", weight=500)
        self.ok("product", "retire", "BOOK-01")

    def returned(self):
        self.product("MUG-01", "5", name="Mug")
        order = self.order(self.customer(), ("MUG-01", 3))
        self.ok("order", "ship", order)
        self.ok("return", "request", order, "MUG-01", "2")


class ProductExportTest(ExportTest):
    def test_csv_is_the_default(self):
        self.catalogue()
        self.assertEqual(
            rows(self.ok("export", "products")),
            [
                PRODUCT_COLUMNS,
                ["P-0001", "MUG-01", "Mug, large", "5.00", "standard", "300", "yes"],
                ["P-0002", "BOOK-01", "Book | paperback", "12.50", "reduced", "500", "no"],
            ],
        )

    def test_csv_has_the_line_endings_of_the_orders_export(self):
        self.catalogue()
        out = self.ok("export", "products", "--format", "csv")
        self.assertNotIn("\r", out)
        self.assertTrue(out.endswith("yes\n") or out.endswith("no\n"))
        self.assertFalse(out.endswith("\n\n"))

    def test_empty_csv_is_the_header(self):
        self.assertEqual(self.ok("export", "products"), ",".join(PRODUCT_COLUMNS) + "\n")

    def test_json_holds_the_values_of_the_csv(self):
        self.catalogue()
        table = rows(self.ok("export", "products"))
        records = json.loads(self.ok("export", "products", "--format", "json"))
        self.assertEqual([list(record) for record in records], [PRODUCT_COLUMNS] * 2)
        self.assertEqual([list(record.values()) for record in records], table[1:])

    def test_empty_json(self):
        self.assertEqual(json.loads(self.ok("export", "products", "--format", "json")), [])

    def test_markdown(self):
        self.catalogue()
        lines = self.ok("export", "products", "--format", "markdown").split("\n")
        self.assertEqual(lines[0], "| " + " | ".join(PRODUCT_COLUMNS) + " |")
        self.assertEqual(lines[1], "| " + " | ".join(["---"] * 7) + " |")
        self.assertEqual(
            cells(lines[2]),
            ["P-0001", "MUG-01", "Mug, large", "5.00", "standard", "300", "yes"],
        )
        self.assertEqual(lines[4:], [""])

    def test_markdown_escapes_pipes(self):
        self.catalogue()
        lines = self.ok("export", "products", "--format", "markdown").split("\n")
        self.assertEqual(cells(lines[3])[2], "Book \\| paperback")

    def test_empty_markdown_is_the_two_header_lines(self):
        out = self.ok("export", "products", "--format", "markdown")
        self.assertEqual(out.count("\n"), 2)
        self.assertTrue(out.startswith("| id | sku |"))

    def test_clerks_may_export_the_catalogue(self):
        self.ok("export", "products", role="clerk")

    def test_unknown_format(self):
        self.ok("export", "products")
        self.assertNotEqual(self.shop("export", "products", "--format", "xml")[0], 0)


class CustomerExportTest(ShopTest):
    def test_csv(self):
        self.customer()
        self.customer("Bo, Jr", "bo@example.org", "BE")
        self.assertEqual(
            rows(self.ok("export", "customers")),
            [
                CUSTOMER_COLUMNS,
                ["C-0001", "Ada Martin", "ada@example.org", "FR"],
                ["C-0002", "Bo, Jr", "bo@example.org", "BE"],
            ],
        )

    def test_json(self):
        self.customer("Zoé", "zoe@example.org")
        records = json.loads(self.ok("export", "customers", "--format", "json"))
        self.assertEqual(
            records, [{"id": "C-0001", "name": "Zoé", "email": "zoe@example.org", "country": "FR"}]
        )

    def test_clerks_are_refused(self):
        self.ok("export", "customers")
        self.customer()
        path = os.path.join(self.data, "customers.md")
        code, out, err = self.shop(
            "export", "customers", "--format", "markdown", "--out", path, role="clerk"
        )
        self.assertEqual(code, 3)
        self.assertNotIn("ada@example.org", out + err)
        self.assertFalse(os.path.exists(path))


class ReturnExportTest(ExportTest):
    def test_csv(self):
        self.returned()
        self.assertEqual(
            rows(self.ok("export", "returns")),
            [RETURN_COLUMNS, ["R-0001", "O-0001", DAY, "requested", "2", "12.00"]],
        )

    def test_follows_the_status(self):
        self.returned()
        self.ok("return", "approve", "R-0001")
        records = json.loads(self.ok("export", "returns", "--format", "json", role="clerk"))
        self.assertEqual(records[0]["status"], "approved")
        self.assertEqual(records[0]["units"], "2")

    def test_empty(self):
        self.assertEqual(self.ok("export", "returns"), ",".join(RETURN_COLUMNS) + "\n")


class OrderExportTest(ExportTest):
    def two_orders(self):
        self.product("MUG-01", "5")
        customer = self.customer()
        self.order(customer, ("MUG-01", 1), today="2026-03-01")
        self.order(customer, ("MUG-01", 2), today="2026-03-05")

    def test_csv_is_unchanged(self):
        self.two_orders()
        expected = (
            "id,date,customer_id,status,goods,shipping,tax,total\n"
            "O-0001,2026-03-01,C-0001,placed,5.00,4.90,1.98,11.88\n"
            "O-0002,2026-03-05,C-0001,placed,10.00,4.90,2.98,17.88\n"
        )
        self.assertEqual(self.ok("export", "orders"), expected)
        self.assertEqual(self.ok("export", "orders", "--format", "csv"), expected)

    def test_json_keeps_the_period(self):
        self.two_orders()
        records = json.loads(
            self.ok("export", "orders", "--format", "json", "--since", "2026-03-02")
        )
        self.assertEqual([record["id"] for record in records], ["O-0002"])
        self.assertEqual(list(records[0]), ORDER_COLUMNS)

    def test_markdown_keeps_the_period(self):
        self.two_orders()
        lines = self.ok(
            "export", "orders", "--format", "markdown", "--until", "2026-03-01"
        ).splitlines()
        self.assertEqual(len(lines), 3)
        self.assertEqual(cells(lines[2])[-1], "11.88")

    def test_stays_for_managers(self):
        self.ok("export", "orders", "--format", "json")
        self.assertEqual(self.shop("export", "orders", "--format", "json", role="clerk")[0], 3)


class FileTest(ExportTest):
    def test_the_file_holds_what_would_be_printed(self):
        self.catalogue()
        for name in ("csv", "json", "markdown"):
            path = os.path.join(self.data, "out." + name)
            printed = self.ok("export", "products", "--format", name)
            said = self.ok("export", "products", "--format", name, "--out", path)
            self.assertEqual(said, "written: {}\n".format(path))
            with open(path, "rb") as handle:
                self.assertEqual(handle.read().decode("utf-8"), printed, name)
