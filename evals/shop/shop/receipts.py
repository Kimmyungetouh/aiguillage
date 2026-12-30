"""The receipt given to a customer, as plain text."""

from . import money, taxes

WIDTH = 44


def _row(label, amount):
    """A label on the left, an amount on the right, on one line."""
    room = WIDTH - len(amount) - 1
    return "{:<{}} {}".format(label[:room], room, amount)


def tax_by_rate(order):
    """{rate: tax} of an order, shipping included."""
    totals = {}
    for line in order.lines:
        rate = line["tax_rate_bp"]
        totals[rate] = totals.get(rate, 0) + line["tax_cents"]
    if order.shipping_cents:
        rate = taxes.rate_of(taxes.SHIPPING_CLASS)
        totals[rate] = totals.get(rate, 0) + order.shipping_tax_cents
    return totals


def render(order, customer):
    rule = "-" * WIDTH
    out = [
        "Receipt {}".format(order.id),
        "Date {}".format(order.created_on),
        "Customer {}".format(customer.name),
        rule,
    ]
    for line in order.lines:
        label = "{} x {}".format(line["quantity"], line["name"])
        out.append(_row(label, money.display(line["net_cents"])))
    out.append(rule)
    out.append(_row("Subtotal", money.display(order.goods_cents)))
    out.append(_row("Shipping", money.display(order.shipping_cents)))
    for rate, cents in sorted(tax_by_rate(order).items()):
        out.append(_row("Tax {}".format(taxes.format_rate(rate)), money.display(cents)))
    out.append(rule)
    out.append(_row("Total", money.display(order.total_cents)))
    return "\n".join(out)
