"""Who may run which command.

A clerk serves customers; a manager also changes what is sold and gives money
back. A command that is not listed here is refused: forgetting a line must
close a door, not open one.
"""

from .errors import AccessError

ROLES = ("clerk", "manager")
EVERYONE = ("clerk", "manager")
MANAGER = ("manager",)

PERMISSIONS = {
    "product.add": MANAGER,
    "product.list": EVERYONE,
    "product.price": MANAGER,
    "product.retire": MANAGER,
    "stock.receive": EVERYONE,
    "stock.show": EVERYONE,
    "customer.add": EVERYONE,
    "customer.list": EVERYONE,
    "cart.new": EVERYONE,
    "cart.add": EVERYONE,
    "cart.remove": EVERYONE,
    "cart.checkout": EVERYONE,
    "order.show": EVERYONE,
    "order.receipt": EVERYONE,
    "order.ship": EVERYONE,
    "order.cancel": MANAGER,
    "supplier.add": MANAGER,
    "supplier.list": EVERYONE,
    "purchase.create": MANAGER,
    "purchase.list": EVERYONE,
    "purchase.receive": EVERYONE,
    "purchase.cancel": MANAGER,
    "return.request": EVERYONE,
    "return.approve": MANAGER,
    "return.reject": MANAGER,
    "export.orders": MANAGER,
    "report.sales": MANAGER,
}


def require(role, permission):
    if role not in PERMISSIONS.get(permission, ()):
        raise AccessError(role, permission)
