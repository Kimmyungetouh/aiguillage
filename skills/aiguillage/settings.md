# Settings of Aiguillage

Follow this file for a request that starts with `config`. You do all of it yourself, without an agent, then you stop: no task is led.

The commands are the same in the three tools; in Codex the user writes `$aiguillage config`. Two differences: a cell holds a model and an effort in Claude Code and Codex, a model alone in Antigravity; the Codex table has a single column, so its commands name no mode.

## The commands

| Request | What you do |
|---|---|
| `config` | Say which settings files exist. If the project has one of an older version (`aiguillage.md` in `.claude/`, `.codex/` or `.agents/`), say that it is no longer read and which file to move it to. Then show the default mode and the whole table in force. Mark the lines that come from the settings of the user, and those that come from the project. Change nothing. |
| `config mode = high` | Change the default mode. |
| `config low ordinary writing = sonnet medium` | Change one cell. Without a mode, the change applies to the default mode, and you say so. |
| `config parallel agents = 2` | Change one of the "Other settings", in every mode unless one is named. |
| `config journal = off` | Stop keeping the design and the journal of each run, or start again with `on`. |
| `config project <change>` | Make any of these changes for the current project only. |
| `config journal` | Show what the journal of the project says: see below. Change nothing. |

## To make a change, in this order

1. Check the value against the list below. If it is not accepted, refuse it, recall the accepted ones, and stop there.
2. Choose the file, with `<tool>` = `claude-code`, `codex` or `antigravity`:
   - `~/.aiguillage/<tool>.md`: the settings of the user, for all their projects. This is the default.
   - `.aiguillage/<tool>.md`, at the root of the project: the settings of this project only, after `config project`.
   - never a file of `routing/`: an update of the skill replaces them.
3. Read that file, even if you think it does not exist: it may hold other settings, and writing it without having read it would lose them. If the reading is refused, change nothing and say so.
4. If it exists, replace or add the one line concerned, and keep all the others, those you do not recognize included. If it does not exist, create it with that line only.
5. Show the saved line, before and after, and name the file it is in. If the project replaces a line you changed for the user, say that the change has no effect here.

A change to one cell writes its whole line, with the other cells copied from the table in force. The format is the one of the routing table; in Codex, there is a single column, named `every run`. This is what a file may look like in Claude Code, with invented values:

```markdown
# Aiguillage settings

- Default mode: high
- Journal: off

| Step | low | medium | high |
|---|---|---|---|
| Ordinary writing | sonnet medium | sonnet medium | sonnet high |

| Setting | low | medium | high |
|---|---|---|---|
| Parallel agents | 2 | 2 | 2 |
```

## Accepted values

- Mode: `low`, `medium`, `high`.
- Model and effort: the ones the routing table lists at its top, or another one your tool offers (in Codex, `list_agent_models` gives them).
- Parallel agents: a whole number, `0` to keep all the work in the session, apart from the review of a delicate change. Tries before moving up: a whole number from 1.
- Journal: `on` or `off`.

Recognize the words of a command and the names of the lines without regard to case, and in the language of the user. If two lines fit, ask which one.

## Reading the journal

The journal is `.aiguillage/journal.md`, at the root of the project. An older version kept it in `.claude/`, `.codex/` or `.agents/`, under the name `aiguillage-journal.md`: read that one too when it exists.

For `config journal`, show for each step and model: the number of agents; how many pieces were kept as first returned; how many were corrected, and for which reason (`tests`, `review`, `brief`, `user`); the confirmed defects; the moves up and the failures; the tokens. Rows written under an older header lack some of these: count them for what they hold.

Then point out the cells the facts argue against:

- a model whose pieces are often corrected for `tests` or `review`, or often move up, on a step: try the next stronger one;
- a model whose pieces are never corrected where a cheaper one exists: try the cheaper one;
- pieces corrected for `brief`: the table is not at fault, the plan or the briefs are.

Say so when there are too few rows to conclude: fewer than about ten agents on a step proves nothing.
