"""Purchase orders: restocking from a supplier.

A purchase is expected until the goods arrive; receiving it is what puts the
units on the shelf.
"""

import dataclasses
import datetime

from . import money, validation
from .errors import ConflictError


@dataclasses.dataclass
class Purchase:
    id: str
    supplier_id: str
    product_id: str
    sku: str
    quantity: int
    unit_cost_cents: int
    ordered_on: str
    expected_on: str
    status: str = "expected"

    @property
    def cost_cents(self):
        return self.quantity * self.unit_cost_cents

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(**{field.name: record[field.name] for field in dataclasses.fields(cls)})


def arrival_day(ordered_on, lead_days):
    day = datetime.date(*(int(part) for part in ordered_on.split("-")))
    return (day + datetime.timedelta(days=lead_days)).isoformat()


class Purchasing:
    def __init__(self, store, catalog, suppliers, stock):
        self.records = store.collection("purchases", "purchase", "B")
        self.catalog = catalog
        self.suppliers = suppliers
        self.stock = stock

    def create(self, supplier_id, sku, quantity, unit_cost_cents, today):
        supplier = self.suppliers.get(supplier_id)
        product = self.catalog.by_sku(sku)
        if not product.active:
            raise ConflictError("{} is no longer sold".format(product.sku))
        record = {
            "supplier_id": supplier.id,
            "product_id": product.id,
            "sku": product.sku,
            "quantity": validation.whole(quantity, "quantity", 1, 100000),
            "unit_cost_cents": validation.whole(unit_cost_cents, "unit cost", 0, 100000000),
            "ordered_on": today,
            "expected_on": arrival_day(today, supplier.lead_days),
            "status": "expected",
        }
        return Purchase.from_record(self.records.add(record))

    def get(self, purchase_id):
        return Purchase.from_record(self.records.get(purchase_id))

    def list(self, status=None):
        purchases = [Purchase.from_record(record) for record in self.records.all()]
        return [entry for entry in purchases if status is None or entry.status == status]

    def late(self, today):
        """Expected purchases whose day has passed."""
        return [entry for entry in self.list("expected") if entry.expected_on < today]

    def receive(self, purchase_id):
        entry = self._close(purchase_id, "received")
        self.stock.receive(entry.product_id, entry.quantity)
        return entry

    def cancel(self, purchase_id):
        return self._close(purchase_id, "cancelled")

    def _close(self, purchase_id, status):
        entry = self.get(purchase_id)
        if entry.status != "expected":
            raise ConflictError("purchase {} is already {}".format(purchase_id, entry.status))
        entry.status = status
        self.records.save(entry.to_record())
        return entry

    def spent(self):
        """What the received goods cost, in cents."""
        return sum(entry.cost_cents for entry in self.list("received"))

    def describe(self, entry):
        return "{} x{} at {}, expected {}".format(
            entry.sku, entry.quantity, money.display(entry.unit_cost_cents), entry.expected_on
        )
