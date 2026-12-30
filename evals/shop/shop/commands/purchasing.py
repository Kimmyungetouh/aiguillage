"""Commands on suppliers and purchases."""

from .. import money
from ..registry import argument, command
from ..tables import table


@command(
    "supplier",
    "add",
    "Add a supplier",
    [
        argument("--name", required=True),
        argument("--email", required=True),
        argument("--lead-days", type=int, default=7),
    ],
)
def add_supplier(shop, args):
    supplier = shop.suppliers.add(args.name, args.email, args.lead_days)
    return "supplier {} added".format(supplier.id)


@command("supplier", "list", "List the suppliers")
def list_suppliers(shop, args):
    rows = [[s.id, s.name, s.email, s.lead_days] for s in shop.suppliers.list()]
    return table(["id", "name", "email", "lead days"], rows)


@command(
    "purchase",
    "create",
    "Order goods from a supplier",
    [
        argument("supplier_id"),
        argument("sku"),
        argument("quantity", type=int),
        argument("--cost", required=True, help="per unit, excluding tax"),
    ],
)
def create(shop, args):
    entry = shop.purchasing.create(
        args.supplier_id, args.sku, args.quantity, money.parse(args.cost, "cost"), shop.today
    )
    return "purchase {} created: {}".format(entry.id, shop.purchasing.describe(entry))


@command(
    "purchase",
    "list",
    "List the purchases",
    [argument("--late", action="store_true", help="only the overdue ones")],
)
def list_purchases(shop, args):
    entries = shop.purchasing.late(shop.today) if args.late else shop.purchasing.list()
    rows = [
        [e.id, e.supplier_id, e.sku, e.quantity, money.display(e.cost_cents), e.expected_on, e.status]
        for e in entries
    ]
    return table(["id", "supplier", "sku", "units", "cost", "expected", "status"], rows)


@command("purchase", "receive", "Put a delivery on the shelf", [argument("purchase_id")])
def receive(shop, args):
    return "purchase {} received".format(shop.purchasing.receive(args.purchase_id).id)


@command("purchase", "cancel", "Cancel an expected purchase", [argument("purchase_id")])
def cancel(shop, args):
    return "purchase {} cancelled".format(shop.purchasing.cancel(args.purchase_id).id)
