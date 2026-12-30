"""Money as integer cents, and the one rounding rule of the shop.

Floats are kept out on purpose: 0.1 + 0.2 is not 0.3, and a receipt that is
one cent off is a bug.
"""

import re

from .errors import ValidationError

CURRENCY = "EUR"
BASIS_POINTS = 10000
AMOUNT = re.compile(r"^(\d+)(?:\.(\d{1,2}))?$")


def round_half_up(numerator, denominator):
    """numerator / denominator rounded half up, for non negative integers."""
    if denominator <= 0 or numerator < 0:
        raise ValueError("round_half_up takes a non negative ratio")
    return (2 * numerator + denominator) // (2 * denominator)


def share(cents, basis_points):
    """A rate applied to an amount: share(1000, 550) is 55."""
    return round_half_up(cents * basis_points, BASIS_POINTS)


def parse(text, field="amount"):
    """'12.5' -> 1250. Refuses signs, thousands separators and third decimals."""
    found = AMOUNT.match(str(text).strip())
    if not found:
        raise ValidationError(field, "expected an amount such as 12.50")
    units, decimals = found.group(1), found.group(2) or ""
    return int(units) * 100 + int(decimals.ljust(2, "0"))


def to_decimal(cents):
    """1250 -> '12.50', for files that other programs read."""
    sign = "-" if cents < 0 else ""
    units, rest = divmod(abs(cents), 100)
    return "{}{}.{:02d}".format(sign, units, rest)


def display(cents):
    """1250 -> '12.50 EUR', for people."""
    return "{} {}".format(to_decimal(cents), CURRENCY)
