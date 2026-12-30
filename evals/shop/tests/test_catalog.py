from shop.errors import ConflictError, NotFoundError, ValidationError

from .helpers import ShopCase


class CatalogTest(ShopCase):
    def test_gives_identifiers_and_upper_cases_skus(self):
        first = self.shop.catalog.add("mug-01", "Mug", 500)
        second = self.shop.catalog.add("mug-02", "Big mug", 700)
        self.assertEqual((first.id, first.sku, second.id), ("P-0001", "MUG-01", "P-0002"))

    def test_sku_is_unique(self):
        self.shop.catalog.add("MUG-01", "Mug", 500)
        with self.assertRaises(ConflictError):
            self.shop.catalog.add("mug-01", "Other", 100)

    def test_refuses_a_negative_price(self):
        with self.assertRaises(ValidationError):
            self.shop.catalog.add("MUG-01", "Mug", -1)

    def test_unknown_product(self):
        with self.assertRaises(NotFoundError):
            self.shop.catalog.by_sku("NOPE")

    def test_retired_product_cannot_be_added(self):
        customer = self.stocked()
        self.shop.catalog.retire("MUG-01")
        cart = self.shop.carts.create(customer.id)
        with self.assertRaises(ConflictError):
            self.shop.carts.add(cart.id, "MUG-01", 1)


class CustomerTest(ShopCase):
    def test_email_is_unique_and_lower_cased(self):
        customer = self.shop.customers.add("Ada", "Ada@Example.org", "fr")
        self.assertEqual((customer.email, customer.country), ("ada@example.org", "FR"))
        with self.assertRaises(ConflictError):
            self.shop.customers.add("Other", "ada@example.org", "FR")

    def test_refuses_a_bad_email(self):
        with self.assertRaises(ValidationError):
            self.shop.customers.add("Ada", "ada", "FR")
