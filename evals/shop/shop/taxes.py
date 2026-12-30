"""Tax classes. Rates are basis points so that 5.5% stays an integer."""

from . import money
from .validation import choice

RATES = {"standard": 2000, "reduced": 550, "zero": 0}
# Shipping is a service, taxed at the standard rate whatever the goods.
SHIPPING_CLASS = "standard"


def rate_of(tax_class):
    return RATES[choice(tax_class, "tax class", RATES)]


def tax_on(base_cents, rate_bp):
    return money.share(base_cents, rate_bp)


def format_rate(rate_bp):
    """2000 -> '20%', 550 -> '5.5%'."""
    units, rest = divmod(rate_bp, 100)
    if not rest:
        return "{}%".format(units)
    return "{}.{}%".format(units, "{:02d}".format(rest).rstrip("0"))
