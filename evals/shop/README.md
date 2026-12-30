# Shop

A small order management application: catalogue, customers, carts, orders,
stock, purchasing, shipping, returns, receipts, CSV export and a sales report.
Python
standard library only.

    python3 -m shop --data DIR <group> <action> [options]
    python3 -m unittest

Global options come before the group: `--data DIR` (default `data`), `--role
clerk|manager` (default `manager`), `--today YYYY-MM-DD` (default the system
date).

## Layout

`shop/` holds the rules, one module per subject. `shop/commands/` only reads
arguments, calls the rules and formats the answer. `shop/app.py` builds the
services on one data folder.

## Conventions

- **Money** is an integer number of cents, never a float. `shop/money.py` is
  the only place that parses, prints or rounds it. Rounding is half up, to the
  cent, applied once per order line: a tax is rounded line by line, and totals
  are sums of rounded amounts. Prices exclude tax.
- **Errors** meant for the user are subclasses of `ShopError`
  (`shop/errors.py`). The command line prints `error: <message>` on stderr and
  exits with the `exit_code` of the class. Never print and return a status
  from a rule.
- **Records** are dataclasses with `to_record()` and `from_record()`, saved
  through a `Collection` of `shop/storage.py`, which gives the identifier
  (`P-0001`). One JSON file per collection. Data written by an older version
  must still load: a new field has a default in `from_record()`.
- **Commands** are declared with the `@command` decorator of
  `shop/registry.py`, in a module of `shop/commands/` imported by its
  `__init__.py`. A handler receives `(shop, args)` and returns the text to
  print.
- **Access**: every command has a line in `PERMISSIONS` of `shop/access.py`.
  A command without one is refused to everybody.
- **Dates** are `YYYY-MM-DD` strings. The current day comes from `shop.today`,
  never from `datetime` directly, so that tests can set it.
