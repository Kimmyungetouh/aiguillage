from shop.errors import ConflictError, NotFoundError
from shop.returns import refund_for

from .helpers import DAY, ShopCase


class ReturnTest(ShopCase):
    def shipped(self):
        order = self.order(self.stocked(), ("MUG-01", 3))
        return self.shop.orders.ship(order.id)

    def test_refunds_goods_with_tax(self):
        order = self.shipped()
        entry = self.shop.returns.request(order.id, "mug-01", 2, DAY)
        self.assertEqual(entry.refund_cents, 1200)

    def test_approval_restocks(self):
        order = self.shipped()
        entry = self.shop.returns.request(order.id, "MUG-01", 1, DAY)
        self.shop.returns.approve(entry.id)
        self.assertEqual(self.shop.stock.level("P-0001").on_hand, 8)
        with self.assertRaises(ConflictError):
            self.shop.returns.reject(entry.id)

    def test_cannot_return_more_than_bought(self):
        order = self.shipped()
        self.shop.returns.request(order.id, "MUG-01", 2, DAY)
        with self.assertRaises(ConflictError):
            self.shop.returns.request(order.id, "MUG-01", 2, DAY)
        with self.assertRaises(NotFoundError):
            self.shop.returns.request(order.id, "BOOK-01", 1, DAY)

    def test_only_shipped_orders(self):
        order = self.order(self.stocked(), ("MUG-01", 1))
        with self.assertRaises(ConflictError):
            self.shop.returns.request(order.id, "MUG-01", 1, DAY)

    def test_unit_by_unit_gives_back_exactly_what_was_paid(self):
        line = {"net_cents": 100, "tax_cents": 0, "quantity": 3}
        refunds = [refund_for(line, already, 1) for already in range(3)]
        self.assertEqual(sum(refunds), 100)
