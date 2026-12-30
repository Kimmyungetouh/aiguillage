"""Who the shop buys from."""

import dataclasses

from . import validation
from .errors import ConflictError


@dataclasses.dataclass
class Supplier:
    id: str
    name: str
    email: str
    lead_days: int

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(
            id=record["id"],
            name=record["name"],
            email=record["email"],
            lead_days=record.get("lead_days", 7),
        )


class Suppliers:
    def __init__(self, store):
        self.records = store.collection("suppliers", "supplier", "F")

    def add(self, name, email, lead_days=7):
        name = validation.text(name, "name")
        if any(record["name"].lower() == name.lower() for record in self.records.all()):
            raise ConflictError("supplier already known: {}".format(name))
        record = {
            "name": name,
            "email": validation.email(email),
            "lead_days": validation.whole(lead_days, "lead days", 0, 365),
        }
        return Supplier.from_record(self.records.add(record))

    def get(self, supplier_id):
        return Supplier.from_record(self.records.get(supplier_id))

    def list(self):
        return [Supplier.from_record(record) for record in self.records.all()]
