---
max_turns: 200
timeout_seconds: 3600
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Lead this task with the aiguillage skill if it is available; otherwise do it directly. Nobody can answer you during the run: decide yourself what this text leaves open.

The shop in this folder only exports orders, and only as CSV. I need more exports and two more reports. Read the README first and follow the conventions of the project. Keep the existing tests passing and add tests for what you add.

## Exports

Commands: `export orders`, `export products`, `export customers`, `export returns`. Each takes `--format csv|json|markdown` (default `csv`, any other value is refused with a non-zero exit) and `--out FILE`. `export orders` keeps its `--since` and `--until`, and its CSV must stay exactly what it is today.

Columns, in this order:

- orders: the ones of today
- products: `id,sku,name,price,tax_class,weight_grams,active`, where `price` is written like the amounts of the orders export (`12.50`) and `active` is `yes` or `no`
- customers: `id,name,email,country`
- returns: `id,order_id,date,status,units,refund`, where `units` is the quantity returned

Rows are sorted by id. The three formats hold the same values:

- `csv`: a header row, then one row per record, with the quoting and the line endings of the orders export. With no record, the header only.
- `json`: an array of objects whose keys are the column names, in column order. Every value is a string, the same as in the CSV (numbers too). With no record, `[]`.
- `markdown`: a table. First `| id | sku | ... |`, then `| --- | --- | ... |`, then one `| ... | ... |` line per record. A `|` inside a value is written `\|`. With no record, the two header lines only.

Every format ends with exactly one newline. With `--out`, the file holds exactly what would have been printed, and the command prints `written: FILE` as today.

Put the rendering of the two new formats in a new module, `shop/formats.py`.

## Reports

Both take `--since` and `--until` (days included, on the date of the order), leave cancelled orders out, and print a table made the same way as the one of `report sales`, with amounts written like there (`12.50 EUR`).

`report products [--limit N]`: one row per product sold, columns `sku`, `name`, `units`, `returned`, `goods`. `units` is the quantity ordered, `returned` the quantity of those orders that is in approved returns (whenever the return was recorded), `goods` the sum of the net amounts of the order lines, returns not deducted. Sorted by `units`, largest first, then by `sku`. `--limit` keeps the first N rows and must be at least 1. No total row. With nothing sold, the header only.

`report taxes`: one row per tax rate, columns `rate`, `base`, `tax`. The base is the net amount taxed at that rate: order lines, and shipping, which is taxed at the standard rate. The tax is the sum of the tax amounts already stored on the orders, never recomputed from the base. Only rates with a base above zero have a row (a 0% base counts), written as on the receipt (`20%`, `5.5%`), lowest rate first. A last row `total` gives the sum of the bases and of the taxes; it is there even when it is zero.

## Access

`export orders` stays for managers only. `export customers` is for managers only too: it is personal data. `export products`, `export returns`, `report products` and `report taxes` are open to clerks and managers.
