---
max_turns: 200
timeout_seconds: 3600
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Lead this task with the aiguillage skill if it is available; otherwise do it directly. Nobody can answer you during the run: decide yourself what this text leaves open.

I want discount codes in the shop in this folder. Read the README first and follow the conventions of the project, above all for money. Keep the existing tests passing (change one only where this request changes what it checks) and add tests for what you add. Put the rules of the discounts in a new module, `shop/discounts.py`.

## Defining codes

`discount add CODE (--percent N | --amount 5.00) [--product SKU]... [--expires YYYY-MM-DD] [--max-uses N]` prints `discount CODE added`.

- A code is 3 to 20 characters among letters, digits and `-`. It is case insensitive, and stored and shown in upper case. It cannot be defined twice.
- Exactly one of `--percent` (whole number from 1 to 100) and `--amount` (above zero, written like the prices).
- `--product` can be repeated and limits the code to these products, which must exist. Without it the code applies to every product.
- `--expires` is the last day on which the code still works.
- `--max-uses` (at least 1) is the number of orders that may use the code.
- A refused definition exits with a non-zero status and records nothing.

`discount list` prints a table like the other lists, sorted by code, with the columns `code`, `value` (`10%` or `5.00 EUR`), `products` (`all`, or the SKUs joined by commas without spaces), `expires` (the day, or `never`) and `uses` (`used/max`, or `used/-` without a limit).

`discount add` is for managers only; `discount list` is open to clerks too.

## Using a code

`cart checkout K-0001 --code CODE`. At most one code per order.

A refused code places no order, reserves no stock, leaves the cart open and does not count as a use. The command then exits with status 1 and prints one of:

- `error: discount code not found: CODE`
- `error: discount code CODE has expired`
- `error: discount code CODE has no use left`
- `error: discount code CODE applies to nothing in this cart`

A use is counted for each placed or shipped order that carries the code: cancelling an order gives its use back. A checkout that fails for any other reason, such as missing stock, does not use the code.

## The amounts

- A percentage is applied to each eligible line on its own, rounded with the rounding rule of the shop.
- A fixed amount is taken once per order. It is capped at the total of the eligible lines, and split between them in proportion to their amounts: each share is rounded down to the cent, then the cents that remain are given one each to the eligible lines, in the order of the cart.
- Nothing ever goes below zero.
- Tax is computed on each line after its discount.
- Shipping is never discounted, but free shipping is decided on the goods after discount.
- A return of a discounted order refunds what the customer actually paid for the returned units, tax included.

## Showing it

Only for an order that has a discount:

- `order show` has a line `discount: -2.50 EUR (CODE)` right after `goods:`. `goods:` and the `line:` rows keep the amounts before discount.
- The receipt has a row `Discount CODE` with `-2.50 EUR`, after `Subtotal` and before `Shipping`, aligned like the other rows. `Subtotal` and the item rows keep the amounts before discount.

`export orders` gets two more columns at the end, `discount_code,discount`: the code and the amount (`2.50`), or an empty code and `0.00`. The `goods` column stays before discount.

In `report sales`, `goods` counts what was actually charged for the goods, after discounts.

## Existing data

The shop is in use. Orders recorded before this change must keep working and look exactly as before with `order show`, the receipt, returns and the reports.
