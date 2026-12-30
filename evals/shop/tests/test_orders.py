from shop.errors import ConflictError

from .helpers import DAY, ShopCase


class CheckoutTest(ShopCase):
    def test_amounts(self):
        customer = self.stocked()
        order = self.order(customer, ("MUG-01", 2), ("BOOK-01", 1))
        self.assertEqual(order.goods_cents, 2200)
        self.assertEqual(order.shipping_cents, 890)
        # 200 on the mugs, 66 on the book, 178 on the shipping.
        self.assertEqual(order.tax_cents, 444)
        self.assertEqual(order.total_cents, 3534)
        self.assertEqual(order.created_on, DAY)

    def test_reserves_stock(self):
        customer = self.stocked()
        self.order(customer, ("MUG-01", 4))
        level = self.shop.stock.level("P-0001")
        self.assertEqual((level.on_hand, level.reserved, level.available), (10, 4, 6))

    def test_not_enough_stock_changes_nothing(self):
        customer = self.stocked()
        cart = self.shop.carts.create(customer.id)
        self.shop.carts.add(cart.id, "MUG-01", 1)
        self.shop.carts.add(cart.id, "BOOK-01", 11)
        with self.assertRaises(ConflictError):
            self.shop.orders.checkout(cart.id, DAY)
        self.assertEqual(self.shop.stock.level("P-0001").reserved, 0)
        self.assertEqual(self.shop.carts.get(cart.id).status, "open")
        self.assertEqual(self.shop.orders.list(), [])

    def test_empty_cart(self):
        customer = self.stocked()
        cart = self.shop.carts.create(customer.id)
        with self.assertRaises(ConflictError):
            self.shop.orders.checkout(cart.id, DAY)

    def test_a_cart_is_checked_out_once(self):
        customer = self.stocked()
        self.order(customer, ("MUG-01", 1))
        with self.assertRaises(ConflictError):
            self.shop.orders.checkout("K-0001", DAY)

    def test_price_change_leaves_old_orders(self):
        customer = self.stocked()
        order = self.order(customer, ("MUG-01", 1))
        self.shop.catalog.set_price("MUG-01", 900)
        self.assertEqual(self.shop.orders.get(order.id).goods_cents, 500)


class LifeCycleTest(ShopCase):
    def test_shipping_takes_units_off_the_shelf(self):
        order = self.order(self.stocked(), ("MUG-01", 3))
        self.shop.orders.ship(order.id)
        level = self.shop.stock.level("P-0001")
        self.assertEqual((level.on_hand, level.reserved), (7, 0))

    def test_cancelling_releases_them(self):
        order = self.order(self.stocked(), ("MUG-01", 3))
        self.shop.orders.cancel(order.id)
        level = self.shop.stock.level("P-0001")
        self.assertEqual((level.on_hand, level.reserved), (10, 0))
        with self.assertRaises(ConflictError):
            self.shop.orders.ship(order.id)
