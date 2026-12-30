"""Figures over the orders. A cancelled order is not a sale."""


def counted(orders):
    return [order for order in orders if order.status != "cancelled"]


def sales_by_day(orders):
    """One entry per day with sales, in time order."""
    days = {}
    for order in counted(orders):
        day = days.setdefault(
            order.created_on,
            {"date": order.created_on, "orders": 0, "goods": 0, "tax": 0, "total": 0},
        )
        day["orders"] += 1
        day["goods"] += order.goods_cents
        day["tax"] += order.tax_cents
        day["total"] += order.total_cents
    return [days[key] for key in sorted(days)]


def totals(days):
    return {key: sum(day[key] for day in days) for key in ("orders", "goods", "tax", "total")}
