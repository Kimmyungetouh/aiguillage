"""Customers. Their country decides the shipping zone."""

import dataclasses

from . import validation
from .errors import ConflictError


@dataclasses.dataclass
class Customer:
    id: str
    name: str
    email: str
    country: str

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(
            id=record["id"],
            name=record["name"],
            email=record["email"],
            country=record["country"],
        )


class Customers:
    def __init__(self, store):
        self.records = store.collection("customers", "customer", "C")

    def add(self, name, email, country):
        email = validation.email(email)
        if any(record["email"] == email for record in self.records.all()):
            raise ConflictError("email already used: {}".format(email))
        country = validation.text(country, "country", 2).upper()
        record = {"name": validation.text(name, "name"), "email": email, "country": country}
        return Customer.from_record(self.records.add(record))

    def get(self, customer_id):
        return Customer.from_record(self.records.get(customer_id))

    def list(self):
        return [Customer.from_record(record) for record in self.records.all()]
