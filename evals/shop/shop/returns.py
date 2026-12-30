"""Returns of shipped goods, and what is refunded for them. Shipping is not."""

import dataclasses

from . import money, validation
from .errors import ConflictError, NotFoundError


@dataclasses.dataclass
class Return:
    id: str
    order_id: str
    created_on: str
    product_id: str
    sku: str
    quantity: int
    refund_cents: int
    status: str = "requested"

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(**{field.name: record[field.name] for field in dataclasses.fields(cls)})


def refund_for(line, already, quantity):
    """The refund for `quantity` units when `already` units are refunded.

    Computed as a difference of running totals, so that returning a line unit
    by unit gives back exactly what it cost, never a cent more.
    """
    paid = line["net_cents"] + line["tax_cents"]
    before = money.round_half_up(paid * already, line["quantity"])
    after = money.round_half_up(paid * (already + quantity), line["quantity"])
    return after - before


class Returns:
    def __init__(self, store, orders, stock):
        self.records = store.collection("returns", "return", "R")
        self.orders = orders
        self.stock = stock

    def list(self):
        return [Return.from_record(record) for record in self.records.all()]

    def get(self, return_id):
        return Return.from_record(self.records.get(return_id))

    def request(self, order_id, sku, quantity, today):
        order = self.orders.get(order_id)
        if order.status != "shipped":
            raise ConflictError("order {} is not shipped".format(order_id))
        line = order.line_for(sku.strip().upper())
        if line is None:
            raise NotFoundError("order line", sku)
        validation.whole(quantity, "quantity")
        already = sum(
            entry.quantity
            for entry in self.list()
            if entry.order_id == order_id
            and entry.product_id == line["product_id"]
            and entry.status != "rejected"
        )
        if already + quantity > line["quantity"]:
            raise ConflictError(
                "only {} unit(s) of {} can be returned".format(line["quantity"] - already, line["sku"])
            )
        record = {
            "order_id": order_id,
            "created_on": today,
            "product_id": line["product_id"],
            "sku": line["sku"],
            "quantity": quantity,
            "refund_cents": refund_for(line, already, quantity),
            "status": "requested",
        }
        return Return.from_record(self.records.add(record))

    def _decide(self, return_id, status):
        entry = self.get(return_id)
        if entry.status != "requested":
            raise ConflictError("return {} is already {}".format(return_id, entry.status))
        entry.status = status
        self.records.save(entry.to_record())
        return entry

    def approve(self, return_id):
        entry = self._decide(return_id, "approved")
        self.stock.receive(entry.product_id, entry.quantity)
        return entry

    def reject(self, return_id):
        return self._decide(return_id, "rejected")
