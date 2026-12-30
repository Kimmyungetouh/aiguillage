"""The current day, which tests and the --today option can set."""

import datetime
import re

from .errors import ValidationError

ISO_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_day(text, field="date"):
    """Checks a YYYY-MM-DD day and returns it as given.

    Days stay strings: they are stored as such and their order as text is
    their order in time.
    """
    if not ISO_DAY.match(str(text)):
        raise ValidationError(field, "expected YYYY-MM-DD")
    try:
        datetime.date(*(int(part) for part in text.split("-")))
    except ValueError:
        raise ValidationError(field, "no such day: {}".format(text))
    return text


class Clock:
    def __init__(self, today=None):
        self._today = parse_day(today, "today") if today else None

    def today(self):
        return self._today or datetime.date.today().isoformat()
