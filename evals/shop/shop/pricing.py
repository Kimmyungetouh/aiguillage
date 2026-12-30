"""What an order costs.

The amounts are computed once, at checkout, and copied into the order: a later
change of price or rate never rewrites a past order.
"""

from . import shipping, taxes


def price_line(product, quantity):
    net = product.price_cents * quantity
    rate = taxes.rate_of(product.tax_class)
    return {
        "product_id": product.id,
        "sku": product.sku,
        "name": product.name,
        "quantity": quantity,
        "unit_price_cents": product.price_cents,
        "tax_rate_bp": rate,
        "net_cents": net,
        "tax_cents": taxes.tax_on(net, rate),
    }


def quote(items, country):
    """The amounts of an order for [(product, quantity)] sent to a country."""
    lines = [price_line(product, quantity) for product, quantity in items]
    goods = sum(line["net_cents"] for line in lines)
    weight = sum(product.weight_grams * quantity for product, quantity in items)
    carriage = shipping.price(country, weight, goods)
    carriage_tax = taxes.tax_on(carriage, taxes.rate_of(taxes.SHIPPING_CLASS))
    tax = sum(line["tax_cents"] for line in lines) + carriage_tax
    return {
        "lines": lines,
        "goods_cents": goods,
        "shipping_cents": carriage,
        "shipping_tax_cents": carriage_tax,
        "tax_cents": tax,
        "total_cents": goods + carriage + tax,
    }
