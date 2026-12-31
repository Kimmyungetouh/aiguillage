# Evaluations

Two questions, two suites. Both use `claude plugin eval` and both make real
model calls, paid by whoever runs them (API bill, or your plan's quota). Run
the commands from the root of the repository.

**Always pass `--tag`.** Without it, `claude plugin eval .` also runs the
comparison cases, three times per side.

## Does the skill do what it says? (`behaviour/`)

| Case | Checks |
|---|---|
| `config-changes-nothing` | `config` shows the table, writes no file, starts no agent |
| `small-stays-in-session` | a small change is done without an agent and without a design file |
| `access-change-is-reviewed` | a one-line change of access right is classed delicate, its design is written down, and another agent reviews it |

```sh
claude plugin eval . --tag behaviour --trust-plugin --scaffold \
  --allow-tools Bash Write Edit --model haiku --runs 1 --ablation none --no-publish
```

Up to about one dollar with haiku leading, nearly all of it in the access case,
whose agents run on the models of the routing table. A stronger `--model` costs more.
The graders are free (no judge model). A weak leader may miss a rule that a
stronger one follows: read the transcript (`--keep-temp`) before blaming the
skill or the case.

## Is a task cheaper with it, for the same quality? (`compare/`)

| Case | Task |
|---|---|
| `exports-and-reports` | ordinary work: several independent pieces that repeat a pattern |
| `discount-codes` | a delicate core (money, existing data) and an ordinary rest |

```sh
python3 evals/compare.py                                   # both cases, one run per side
python3 evals/compare.py --case discount-codes --runs 3 --max-cost 40
python3 evals/compare.py --from evals/results/compare-....json   # judge again, free
```

**Several dollars per run.** `--max-cost` (15 USD by default) stops new runs
once spent; runs already started still finish. A stopped evaluation is marked
`PARTIAL`. The script exits with status 1 when the result is partial, a run is
in error or a case is missing: to judge a result of one case, pass `--case`
again.

Each run is judged by tests the agent never sees (`hidden/`), and measured with
`scripts/measure.py`. The table gives, for each run, tests passed, cost, the
share of the session in that cost, agents and minutes. One run per side proves
nothing.

`--from` needs the folders kept in `/private/tmp/e-*` by the runs: they do not
survive a cleanup of `/tmp`. Any other path in the result is refused. Never run git inside one. The hidden tests execute
code written by a model, on your machine, as you: with a throwaway copy and a
bare environment, but no sandbox.

## The project (`shop/`)

A small order management application, standard library only. Its README states
the conventions an agent is expected to find and follow. `cd evals/shop &&
python3 -m unittest`.

## Adding a case

A folder under `behaviour/` or `compare/` with:

- `case.yaml`: `name`, `tags` (`[behaviour]` or `[compare]`), `scaffold_script`;
- `scaffold.sh`: copy one from a neighbour;
- `prompt.md`: limits in the front matter, then the request;
- `graders/`: at least one. Keep behaviour graders free (`regex`, `tool_used`).

A comparison case also needs:

- a prompt that works without the skill, and from which every hidden test
  follows: names, formats, messages. What a reasonable reader could decide
  otherwise is either said or not tested;
- `hidden/test_*.py`, which drive the shop through its command line only
  (see `hidden/support.py`);
- `reference.patch`, a solution, to prove the tests can be passed.

Check it before paying for runs: the hidden tests must all fail on `shop/` and
all pass on a patched copy.

```sh
case=$PWD/evals/compare/discount-codes
copy=$(mktemp -d) && cp -R evals/shop/. "$copy" && cd "$copy"
patch -p1 < "$case/reference.patch"
SHOP_UNDER_TEST=$copy PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest discover -s "$case/hidden" -t "$case/hidden"
```
