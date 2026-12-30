import unittest

from shop import shipping, taxes
from shop.clock import Clock, parse_day
from shop.errors import ValidationError


class TaxTest(unittest.TestCase):
    def test_formats_rates(self):
        self.assertEqual(taxes.format_rate(2000), "20%")
        self.assertEqual(taxes.format_rate(550), "5.5%")
        self.assertEqual(taxes.format_rate(0), "0%")

    def test_unknown_class(self):
        with self.assertRaises(ValidationError):
            taxes.rate_of("luxury")


class ShippingTest(unittest.TestCase):
    def test_bracket_by_weight(self):
        self.assertEqual(shipping.price("FR", 1000, 100), 490)
        self.assertEqual(shipping.price("FR", 1001, 100), 890)
        self.assertEqual(shipping.price("BE", 9000, 100), 2990)

    def test_free_from_the_threshold(self):
        self.assertEqual(shipping.price("FR", 1000, 6000), 0)
        self.assertEqual(shipping.price("DE", 1000, 6000), 990)

    def test_unknown_country(self):
        with self.assertRaises(ValidationError):
            shipping.price("ZZ", 100, 100)


class ClockTest(unittest.TestCase):
    def test_fixed_day(self):
        self.assertEqual(Clock("2026-02-28").today(), "2026-02-28")

    def test_refuses_impossible_days(self):
        for text in ("2026-02-30", "26-01-01", "tomorrow"):
            with self.assertRaises(ValidationError):
                parse_day(text)
