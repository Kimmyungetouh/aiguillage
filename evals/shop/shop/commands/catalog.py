"""Commands on products and stock."""

from .. import money, taxes
from ..registry import argument, command
from ..tables import table


@command(
    "product",
    "add",
    "Add a product",
    [
        argument("--sku", required=True),
        argument("--name", required=True),
        argument("--price", required=True, help="excluding tax, such as 12.50"),
        argument("--tax-class", default="standard", choices=sorted(taxes.RATES)),
        argument("--weight", type=int, default=0, help="grams"),
    ],
)
def add(shop, args):
    product = shop.catalog.add(
        args.sku, args.name, money.parse(args.price, "price"), args.tax_class, args.weight
    )
    return "product {} added: {}".format(product.id, product.sku)


@command("product", "list", "List the catalogue")
def list_products(shop, args):
    rows = [
        [p.sku, p.name, money.display(p.price_cents), p.tax_class, "yes" if p.active else "no"]
        for p in shop.catalog.list()
    ]
    return table(["sku", "name", "price", "tax", "sold"], rows)


@command("product", "price", "Change a price", [argument("sku"), argument("price")])
def price(shop, args):
    product = shop.catalog.set_price(args.sku, money.parse(args.price, "price"))
    return "{} now costs {}".format(product.sku, money.display(product.price_cents))


@command("product", "retire", "Stop selling a product", [argument("sku")])
def retire(shop, args):
    return "{} retired".format(shop.catalog.retire(args.sku).sku)


@command(
    "stock",
    "receive",
    "Put units on the shelf",
    [argument("sku"), argument("quantity", type=int)],
)
def receive(shop, args):
    product = shop.catalog.by_sku(args.sku)
    level = shop.stock.receive(product.id, args.quantity)
    return "{}: {} on hand".format(product.sku, level.on_hand)


@command("stock", "show", "Show the stock levels")
def show(shop, args):
    rows = []
    for product in shop.catalog.list():
        level = shop.stock.level(product.id)
        rows.append([product.sku, level.on_hand, level.reserved, level.available])
    return table(["sku", "on hand", "reserved", "available"], rows)
