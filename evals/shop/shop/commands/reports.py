"""Report commands."""

from .. import money, reports
from ..clock import parse_day
from ..registry import argument, command
from ..tables import table

PERIOD = [argument("--since", help="first day"), argument("--until", help="last day")]


def period(args):
    since = parse_day(args.since, "since") if args.since else None
    until = parse_day(args.until, "until") if args.until else None
    return since, until


@command("report", "sales", "Sales by day", PERIOD)
def sales(shop, args):
    days = reports.sales_by_day(shop.orders.list(*period(args)))
    rows = [
        [
            day["date"],
            day["orders"],
            money.display(day["goods"]),
            money.display(day["tax"]),
            money.display(day["total"]),
        ]
        for day in days
    ]
    total = reports.totals(days)
    rows.append(
        ["total", total["orders"]]
        + [money.display(total[key]) for key in ("goods", "tax", "total")]
    )
    return table(["date", "orders", "goods", "tax", "total"], rows)
