"""Commands on returns."""

from .. import money
from ..registry import argument, command


@command(
    "return",
    "request",
    "Record a return",
    [argument("order_id"), argument("sku"), argument("quantity", type=int)],
)
def request(shop, args):
    entry = shop.returns.request(args.order_id, args.sku, args.quantity, shop.today)
    return "return {} requested: refund {}".format(entry.id, money.display(entry.refund_cents))


@command("return", "approve", "Accept a return and restock", [argument("return_id")])
def approve(shop, args):
    entry = shop.returns.approve(args.return_id)
    return "return {} approved: refund {}".format(entry.id, money.display(entry.refund_cents))


@command("return", "reject", "Refuse a return", [argument("return_id")])
def reject(shop, args):
    return "return {} rejected".format(shop.returns.reject(args.return_id).id)
