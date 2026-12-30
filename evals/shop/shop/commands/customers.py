"""Commands on customers."""

from ..registry import argument, command
from ..tables import table


@command(
    "customer",
    "add",
    "Add a customer",
    [
        argument("--name", required=True),
        argument("--email", required=True),
        argument("--country", required=True, help="two letters, such as FR"),
    ],
)
def add(shop, args):
    customer = shop.customers.add(args.name, args.email, args.country)
    return "customer {} added".format(customer.id)


@command("customer", "list", "List the customers")
def list_customers(shop, args):
    rows = [[c.id, c.name, c.email, c.country] for c in shop.customers.list()]
    return table(["id", "name", "email", "country"], rows)
