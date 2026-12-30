"""The services of the shop, built on one data folder."""

from .carts import Carts
from .clock import Clock
from .customers import Customers
from .orders import Orders
from .products import Catalog
from .purchasing import Purchasing
from .returns import Returns
from .stock import Stock
from .storage import Store
from .suppliers import Suppliers


class Shop:
    def __init__(self, directory, today=None):
        store = Store(directory)
        self.clock = Clock(today)
        self.catalog = Catalog(store)
        self.customers = Customers(store)
        self.stock = Stock(store)
        self.carts = Carts(store, self.catalog, self.customers)
        self.orders = Orders(store, self.catalog, self.customers, self.carts, self.stock)
        self.returns = Returns(store, self.orders, self.stock)
        self.suppliers = Suppliers(store)
        self.purchasing = Purchasing(store, self.catalog, self.suppliers, self.stock)

    @property
    def today(self):
        return self.clock.today()
