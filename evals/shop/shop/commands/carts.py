"""Commands on carts."""

from .. import money
from ..registry import argument, command


@command("cart", "new", "Open a cart", [argument("customer_id")])
def new(shop, args):
    return "cart {} opened".format(shop.carts.create(args.customer_id).id)


@command(
    "cart",
    "add",
    "Put a product in a cart",
    [argument("cart_id"), argument("sku"), argument("quantity", type=int)],
)
def add(shop, args):
    cart = shop.carts.add(args.cart_id, args.sku, args.quantity)
    return "cart {}: {} line(s)".format(cart.id, len(cart.order))


@command("cart", "remove", "Take a product out of a cart", [argument("cart_id"), argument("sku")])
def remove(shop, args):
    cart = shop.carts.remove(args.cart_id, args.sku)
    return "cart {}: {} line(s)".format(cart.id, len(cart.order))


@command("cart", "checkout", "Turn a cart into an order", [argument("cart_id")])
def checkout(shop, args):
    order = shop.orders.checkout(args.cart_id, shop.today)
    return "order {} placed: total {}".format(order.id, money.display(order.total_cents))
