"""The catalogue."""

import dataclasses

from . import taxes, validation
from .errors import ConflictError, NotFoundError


@dataclasses.dataclass
class Product:
    id: str
    sku: str
    name: str
    price_cents: int
    tax_class: str
    weight_grams: int
    active: bool = True

    def to_record(self):
        return dataclasses.asdict(self)

    @classmethod
    def from_record(cls, record):
        return cls(
            id=record["id"],
            sku=record["sku"],
            name=record["name"],
            price_cents=record["price_cents"],
            tax_class=record["tax_class"],
            weight_grams=record["weight_grams"],
            active=record.get("active", True),
        )


class Catalog:
    def __init__(self, store):
        self.records = store.collection("products", "product", "P")

    def add(self, sku, name, price_cents, tax_class="standard", weight_grams=0):
        sku = validation.text(sku, "sku", 24).upper()
        if self.find_sku(sku):
            raise ConflictError("sku already used: {}".format(sku))
        taxes.rate_of(tax_class)
        record = {
            "sku": sku,
            "name": validation.text(name, "name"),
            "price_cents": validation.whole(price_cents, "price", 0, 100000000),
            "tax_class": tax_class,
            "weight_grams": validation.whole(weight_grams, "weight", 0, 100000),
            "active": True,
        }
        return Product.from_record(self.records.add(record))

    def get(self, product_id):
        return Product.from_record(self.records.get(product_id))

    def find_sku(self, sku):
        wanted = str(sku).strip().upper()
        for record in self.records.all():
            if record["sku"] == wanted:
                return Product.from_record(record)
        return None

    def by_sku(self, sku):
        product = self.find_sku(sku)
        if product is None:
            raise NotFoundError("product", sku)
        return product

    def list(self, active_only=False):
        products = [Product.from_record(record) for record in self.records.all()]
        return [product for product in products if product.active or not active_only]

    def set_price(self, sku, price_cents):
        """Changes the price of new orders only: an order copies its prices."""
        product = self.by_sku(sku)
        product.price_cents = validation.whole(price_cents, "price", 0, 100000000)
        self.records.save(product.to_record())
        return product

    def retire(self, sku):
        product = self.by_sku(sku)
        product.active = False
        self.records.save(product.to_record())
        return product
