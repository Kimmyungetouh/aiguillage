"""Errors that are shown to the user.

The command line catches ShopError only: anything else is a bug and keeps its
traceback.
"""


class ShopError(Exception):
    exit_code = 1


class ValidationError(ShopError):
    """A value given by the user is not acceptable."""

    def __init__(self, field, problem):
        super().__init__("invalid {}: {}".format(field, problem))
        self.field = field


class NotFoundError(ShopError):
    def __init__(self, kind, key):
        super().__init__("{} not found: {}".format(kind, key))
        self.kind = kind
        self.key = key


class ConflictError(ShopError):
    """The request is valid but the current state forbids it."""


class AccessError(ShopError):
    exit_code = 3

    def __init__(self, role, permission):
        super().__init__("role {} may not run {}".format(role, permission))
