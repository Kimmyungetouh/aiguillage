import unittest

from shop import money
from shop.errors import ValidationError


class MoneyTest(unittest.TestCase):
    def test_rounds_half_up(self):
        self.assertEqual(money.round_half_up(5, 10), 1)
        self.assertEqual(money.round_half_up(4, 10), 0)
        self.assertEqual(money.round_half_up(25, 10), 3)

    def test_share_of_an_amount(self):
        self.assertEqual(money.share(1000, 550), 55)
        self.assertEqual(money.share(999, 2000), 200)

    def test_parses_amounts(self):
        self.assertEqual(money.parse("12"), 1200)
        self.assertEqual(money.parse("12.5"), 1250)
        self.assertEqual(money.parse("0.05"), 5)

    def test_refuses_what_is_not_an_amount(self):
        for text in ("-1", "1,50", "1.005", "", "abc"):
            with self.assertRaises(ValidationError):
                money.parse(text)

    def test_formats(self):
        self.assertEqual(money.to_decimal(5), "0.05")
        self.assertEqual(money.to_decimal(-250), "-2.50")
        self.assertEqual(money.display(1250), "12.50 EUR")
