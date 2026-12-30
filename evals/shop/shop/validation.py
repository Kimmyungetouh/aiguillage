"""Checks shared by the rules. Each returns the cleaned value."""

import re

from .errors import ValidationError

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def text(value, field, limit=80):
    cleaned = str(value or "").strip()
    if not cleaned:
        raise ValidationError(field, "must not be empty")
    if len(cleaned) > limit:
        raise ValidationError(field, "longer than {} characters".format(limit))
    return cleaned


def whole(value, field, minimum=1, maximum=1000000):
    # bool is an int in Python: refuse it explicitly.
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(field, "expected a whole number")
    if not minimum <= value <= maximum:
        raise ValidationError(field, "must be between {} and {}".format(minimum, maximum))
    return value


def choice(value, field, accepted):
    if value not in accepted:
        raise ValidationError(field, "expected one of {}".format(", ".join(sorted(accepted))))
    return value


def email(value, field="email"):
    cleaned = text(value, field, 120).lower()
    if not EMAIL.match(cleaned):
        raise ValidationError(field, "not an email address")
    return cleaned
