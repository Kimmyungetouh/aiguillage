"""Orders: a checked out cart with its amounts frozen."""

import dataclasses

from . import pricing
from .errors import ConflictError

STATUSES = ("placed", "shipped", "cancelled")


@dataclasses.dataclass
class Order:
    id: str
    customer_id: str
    created_on: str
    status: str
    lines: list
    goods_cents: int
    shipping_cents: int
    shipping_tax_cents: int
    tax_cents: int
    total_cents: int

    def quantities(self):
        return {line["product_id"]: line["quantity"] for line in self.lines}

    def line_for(self, sku):
        for line in self.lines:
            if line["sku"] == sku:
                return line
        return None

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(**{field.name: record[field.name] for field in dataclasses.fields(cls)})


class Orders:
    def __init__(self, store, catalog, customers, carts, stock):
        self.records = store.collection("orders", "order", "O")
        self.catalog = catalog
        self.customers = customers
        self.carts = carts
        self.stock = stock

    def checkout(self, cart_id, today):
        cart = self.carts.get(cart_id)
        if cart.status != "open":
            raise ConflictError("cart {} is already checked out".format(cart_id))
        if not cart.lines:
            raise ConflictError("cart {} is empty".format(cart_id))
        customer = self.customers.get(cart.customer_id)
        items = [(self.catalog.get(key), quantity) for key, quantity in cart.items()]
        amounts = pricing.quote(items, customer.country)
        # Stock is taken last among the checks, so a refusal changes nothing.
        self.stock.reserve(dict(cart.items()))
        record = dict(amounts, customer_id=customer.id, created_on=today, status="placed")
        order = Order.from_record(self.records.add(record))
        self.carts.close(cart)
        return order

    def get(self, order_id):
        return Order.from_record(self.records.get(order_id))

    def list(self, since=None, until=None):
        """Orders by identifier, between two days included."""
        orders = [Order.from_record(record) for record in self.records.all()]
        return [
            order
            for order in orders
            if (since is None or order.created_on >= since)
            and (until is None or order.created_on <= until)
        ]

    def _move(self, order_id, status):
        order = self.get(order_id)
        if order.status != "placed":
            raise ConflictError("order {} is already {}".format(order_id, order.status))
        order.status = status
        self.records.save(order.to_record())
        return order

    def ship(self, order_id):
        order = self._move(order_id, "shipped")
        self.stock.consume(order.quantities())
        return order

    def cancel(self, order_id):
        order = self._move(order_id, "cancelled")
        self.stock.release(order.quantities())
        return order
