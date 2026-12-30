"""Carts: what a customer intends to buy. Prices are not kept here."""

import dataclasses

from . import validation
from .errors import ConflictError, NotFoundError


@dataclasses.dataclass
class Cart:
    id: str
    customer_id: str
    lines: dict  # product identifier -> quantity
    order: list  # product identifiers, in the order they were added
    status: str = "open"

    def items(self):
        return [(product_id, self.lines[product_id]) for product_id in self.order]

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(
            id=record["id"],
            customer_id=record["customer_id"],
            lines=record["lines"],
            order=record["order"],
            status=record.get("status", "open"),
        )


class Carts:
    def __init__(self, store, catalog, customers):
        self.records = store.collection("carts", "cart", "K")
        self.catalog = catalog
        self.customers = customers

    def create(self, customer_id):
        self.customers.get(customer_id)
        record = {"customer_id": customer_id, "lines": {}, "order": [], "status": "open"}
        return Cart.from_record(self.records.add(record))

    def get(self, cart_id):
        return Cart.from_record(self.records.get(cart_id))

    def _open(self, cart_id):
        cart = self.get(cart_id)
        if cart.status != "open":
            raise ConflictError("cart {} is already checked out".format(cart_id))
        return cart

    def add(self, cart_id, sku, quantity):
        cart = self._open(cart_id)
        product = self.catalog.by_sku(sku)
        if not product.active:
            raise ConflictError("{} is no longer sold".format(product.sku))
        validation.whole(quantity, "quantity", 1, 1000)
        if product.id not in cart.lines:
            cart.order.append(product.id)
        cart.lines[product.id] = cart.lines.get(product.id, 0) + quantity
        self.records.save(cart.to_record())
        return cart

    def remove(self, cart_id, sku):
        cart = self._open(cart_id)
        product = self.catalog.by_sku(sku)
        if product.id not in cart.lines:
            raise NotFoundError("cart line", product.sku)
        del cart.lines[product.id]
        cart.order.remove(product.id)
        self.records.save(cart.to_record())
        return cart

    def close(self, cart):
        cart.status = "checked_out"
        self.records.save(cart.to_record())
