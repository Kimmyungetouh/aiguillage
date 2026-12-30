"""Commands on orders."""

from .. import money, receipts
from ..registry import argument, command


@command("order", "show", "Show an order", [argument("order_id")])
def show(shop, args):
    order = shop.orders.get(args.order_id)
    out = [
        "order: {}".format(order.id),
        "customer: {}".format(order.customer_id),
        "date: {}".format(order.created_on),
        "status: {}".format(order.status),
    ]
    for line in order.lines:
        out.append(
            "line: {} x{} {}".format(line["sku"], line["quantity"], money.display(line["net_cents"]))
        )
    out.append("goods: {}".format(money.display(order.goods_cents)))
    out.append("shipping: {}".format(money.display(order.shipping_cents)))
    out.append("tax: {}".format(money.display(order.tax_cents)))
    out.append("total: {}".format(money.display(order.total_cents)))
    return "\n".join(out)


@command("order", "receipt", "Print the receipt of an order", [argument("order_id")])
def receipt(shop, args):
    order = shop.orders.get(args.order_id)
    return receipts.render(order, shop.customers.get(order.customer_id))


@command("order", "ship", "Mark an order as shipped", [argument("order_id")])
def ship(shop, args):
    return "order {} shipped".format(shop.orders.ship(args.order_id).id)


@command("order", "cancel", "Cancel an order not shipped yet", [argument("order_id")])
def cancel(shop, args):
    return "order {} cancelled".format(shop.orders.cancel(args.order_id).id)
