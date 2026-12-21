# Routing of the models

Table read by the `aiguillage` skill at every run. Change it by hand or with `/aiguillage config <change>`.

Models (`Model` of `invoke_subagent`), from the cheapest to the strongest: `flash_lite`, `flash`, `pro`. `inherit` is accepted too. These are the accepted values, and the order in which a failing piece moves up.

The mode (`low`, `medium`, `high`) selects the column.

- Default mode: medium
- Journal: on

| Step | low | medium | high | Type | What for |
|---|---|---|---|---|---|
| Plan | flash | pro | pro | `research` | Split, order, spot the risks and the delicate pieces |
| Delicate writing | pro | pro | pro | `self` | Money, security, concurrency, data, public interface, unclear need |
| Ordinary writing | flash_lite | flash | flash | `self` | The rest of the code, when the plan is clear |
| Mechanical writing | flash_lite | flash_lite | flash_lite | `self` | Repeated pattern whose first occurrence is validated |
| Interface: design | flash | pro | pro | `self` | Real mock-up: stylesheet and markup of every screen and every state |
| Interface: wiring | flash_lite | flash | flash | `self` | Connect the mock-up: state, calls, navigation, loading, errors |
| Interface: visual check | flash | flash | pro | `self` | Open in the browser at phone width and list the gaps with the mock-up |
| Tests: writing | flash | flash | flash | `self` | Choose what to test and the edge cases |
| Tests: running | flash_lite | flash_lite | flash_lite | `self` | Run, count, report the failures without fixing |
| Code search | flash_lite | flash_lite | flash_lite | `research` | Find where something is |
| Review | flash | pro | pro | `research` | Look for defects in the diff, without knowing the author's conclusions |
| Diagnosis | pro | pro | pro | `research` | Find the cause of a failure that resists, without modifying |

## Other settings

| Setting | low | medium | high |
|---|---|---|---|
| Recommended session | flash | pro | pro |
| Review: timing | at the end, on the whole diff | at the end, on the whole diff | each delicate piece as soon as it is written, then the whole diff at the end |
| Parallel agents | 2 | 3 | 4 |
| Tries before moving up | 2 | 2 | 2 |
| Move-up ceiling | pro | pro | pro |
