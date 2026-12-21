# Routing of the models

Table read by the `aiguillage` skill at every run. Change it by hand or with `/aiguillage config <change>`.

Models, from the cheapest to the strongest: `haiku`, `sonnet`, `opus`, `fable`. Efforts, from the lowest to the highest: `low`, `medium`, `high`, `xhigh`, `max`. These are the accepted values, and the order in which a failing piece moves up.

The mode (`low`, `medium`, `high`) selects the column. It is not the effort: each cell gives a model, then an effort.

- Default mode: medium
- Journal: on

| Step | low | medium | high | What for |
|---|---|---|---|---|
| Plan | sonnet high | opus high | fable high | Split, order, spot the risks and the delicate pieces |
| Delicate writing | opus medium | opus high | fable high | Money, security, concurrency, data, public interface, unclear need |
| Ordinary writing | haiku high | sonnet medium | sonnet high | The rest of the code, when the plan is clear |
| Mechanical writing | haiku medium | haiku medium | haiku medium | Repeated pattern whose first occurrence is validated |
| Interface: design | sonnet high | opus high | fable high | Real mock-up: stylesheet and markup of every screen and every state |
| Interface: wiring | haiku high | sonnet medium | sonnet high | Connect the mock-up: state, calls, navigation, loading, errors |
| Interface: visual check | sonnet medium | sonnet high | opus high | Open in the browser at phone width and list the gaps with the mock-up |
| Tests: writing | sonnet medium | sonnet medium | sonnet high | Choose what to test and the edge cases |
| Tests: running | haiku medium | haiku medium | haiku medium | Run, count, report the failures without fixing |
| Code search | haiku low | haiku low | haiku low | Find where something is |
| Review | sonnet high | opus high | fable high | Look for defects in the diff, without knowing the author's conclusions |
| Diagnosis | opus high | fable high | fable high | Find the cause of a failure that resists, without modifying |

## Other settings

| Setting | low | medium | high |
|---|---|---|---|
| Recommended session | sonnet | opus | fable |
| Review: timing | at the end, on the whole diff | at the end, on the whole diff | each delicate piece as soon as it is written, then the whole diff at the end |
| Parallel agents | 2 | 3 | 4 |
| Tries before moving up | 2 | 2 | 2 |
| Move-up ceiling | opus high | fable high | fable xhigh |

## Price benchmarks

API prices recorded on 2026-11-03, per million tokens (input / output). Check them again before tuning the table on them.

| Model | Price | Ratio to haiku |
|---|---|---|
| haiku | $0.10 / $0.50 | 1 |
| sonnet | $2 / $10 | 20 |
| opus | $4 / $20 | 40 |
| fable | $8 / $40 | 80 |

What these ratios say for tuning the table:

- From sonnet to opus, then from opus to fable, the price only doubles. A failed try at the level below therefore costs more than the difference: for a delicate piece, the right model the first time is the better choice.
- Haiku costs twenty times less than sonnet. Everything that is reading, searching, running and repeating goes to it, and lowering its effort saves almost nothing.
- The effort weighs as much as the model on the spending. `high` is enough almost everywhere; `xhigh` and `max` are only justified on a piece that has already resisted.
