"""CSV export, for the accounting software."""

import csv
import io

from . import money

ORDER_COLUMNS = ["id", "date", "customer_id", "status", "goods", "shipping", "tax", "total"]


def order_row(order):
    return [
        order.id,
        order.created_on,
        order.customer_id,
        order.status,
        money.to_decimal(order.goods_cents),
        money.to_decimal(order.shipping_cents),
        money.to_decimal(order.tax_cents),
        money.to_decimal(order.total_cents),
    ]


def to_csv(columns, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(rows)
    return out.getvalue()


def orders_csv(orders):
    return to_csv(ORDER_COLUMNS, [order_row(order) for order in orders])
