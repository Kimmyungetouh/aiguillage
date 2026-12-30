"""Stock levels: what is on the shelf and what is promised to orders."""

import dataclasses

from . import validation
from .errors import ConflictError


@dataclasses.dataclass
class Level:
    id: str  # the product identifier
    on_hand: int = 0
    reserved: int = 0

    @property
    def available(self):
        return self.on_hand - self.reserved

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(record["id"], record.get("on_hand", 0), record.get("reserved", 0))


class Stock:
    def __init__(self, store):
        self.records = store.collection("stock", "stock level", "S")

    def level(self, product_id):
        record = self.records.find(product_id)
        return Level.from_record(record) if record else Level(product_id)

    def receive(self, product_id, quantity):
        level = self.level(product_id)
        level.on_hand += validation.whole(quantity, "quantity")
        self.records.save(level.to_record())
        return level

    def reserve(self, wanted):
        """Reserves {product_id: quantity}, all of it or nothing."""
        levels = []
        for product_id, quantity in wanted.items():
            level = self.level(product_id)
            if level.available < quantity:
                raise ConflictError(
                    "not enough stock for {}: {} available".format(product_id, level.available)
                )
            level.reserved += quantity
            levels.append(level)
        for level in levels:
            self.records.save(level.to_record())

    def release(self, held):
        """Gives back the reservations of a cancelled order."""
        for product_id, quantity in held.items():
            level = self.level(product_id)
            level.reserved -= quantity
            self.records.save(level.to_record())

    def consume(self, held):
        """Takes reserved units off the shelf when an order leaves."""
        for product_id, quantity in held.items():
            level = self.level(product_id)
            level.reserved -= quantity
            level.on_hand -= quantity
            self.records.save(level.to_record())
