"""Shipping prices by zone and weight, excluding tax."""

from .errors import ValidationError

ZONES = {
    "FR": "home",
    "BE": "europe",
    "DE": "europe",
    "ES": "europe",
    "IT": "europe",
    "LU": "europe",
    "NL": "europe",
}
# Per zone: (heaviest parcel in grams, price in cents). None has no limit.
BRACKETS = {
    "home": [(1000, 490), (5000, 890), (None, 1490)],
    "europe": [(1000, 990), (5000, 1590), (None, 2990)],
}
# Goods from this amount, excluding tax, travel free.
FREE_FROM = {"home": 6000, "europe": 12000}


def zone_of(country):
    try:
        return ZONES[country]
    except KeyError:
        raise ValidationError("country", "we do not ship to {}".format(country))


def price(country, weight_grams, goods_cents):
    zone = zone_of(country)
    if goods_cents >= FREE_FROM[zone]:
        return 0
    for heaviest, cents in BRACKETS[zone]:
        if heaviest is None or weight_grams <= heaviest:
            return cents
    raise AssertionError("the last bracket of a zone has no limit")
