"""Export commands."""

from .. import export
from ..clock import parse_day
from ..registry import argument, command


def deliver(text, path):
    """Returns the text to print, or writes it to a file and says so."""
    if not path:
        return text
    with open(path, "w", encoding="utf-8", newline="") as out:
        out.write(text)
    return "written: {}".format(path)


@command(
    "export",
    "orders",
    "Export the orders as CSV",
    [argument("--since"), argument("--until"), argument("--out", help="file to write")],
)
def orders(shop, args):
    since = parse_day(args.since, "since") if args.since else None
    until = parse_day(args.until, "until") if args.until else None
    return deliver(export.orders_csv(shop.orders.list(since, until)), args.out)
