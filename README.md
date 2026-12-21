# Aiguillage

[Français](README.fr.md)

Aiguillage is a skill for coding agents. When you ask for it, the agent stops doing everything itself: it leads the work and hands each step (plan, writing, tests, review) to the model best suited to it, following a table you can tune.

It comes in three variants, one per tool: Claude Code, Codex, and Gemini (Antigravity).

*Aiguillage* is the French word for the railway points that send each train onto the right track.

## The idea

Every model in a family can write code, but they do not cost the same, and the most expensive one is wasted on reading logs or repeating a pattern. The skill applies one rule:

- the strongest model goes where it reads little and decides a lot: the plan, the review, the diagnosis of a stubborn failure;
- the cheapest model goes where it reads or repeats a lot: searching the code, running the tests, applying a pattern that is already validated.

The aim is a result of comparable quality for less time and money. It does not beat what the best model would do alone.

## What the agent does

1. **Gauges the task** and tells you in one line where it stands:
   - *small*: a few changes, known target. The agent does it itself, with no sub-agent, because delegating would cost more than the work;
   - *ordinary*: several files, a clear need, patterns already in the code;
   - *delicate*: money, security, access rights, concurrency, data migration, a public interface, an unclear need, or a change that crosses many modules.
2. **Plans**: the pieces, the files of each one, the order, what can be reused, the criterion that says a piece is finished, the risks, and which pieces are delicate.
3. **Writes one piece at a time**, each given to the model of its line in the table, with a brief that names the files to read so the sub-agent does not spend its budget exploring.
4. **Builds a user interface in three passes**: a real mock-up (stylesheet and markup of every screen and state), then the wiring, then a visual check in the browser.
5. **Tests**: choosing what to test goes to a model with judgment; running the tests and reporting failures goes to the cheapest one.
6. **Has the diff reviewed** by a different agent from the one that wrote it, without telling it the author's conclusions, then checks each reported defect before fixing anything.
7. **Adapts along the way**: after a set number of failures on the same piece it moves up to a stronger model, it asks for a read-only diagnosis when the cause is not understood, it moves repeated patterns down to the cheapest model, and it stops and tells you when the ceiling fails too.
8. **Reports**: what is done and verified, what remains, and which model handled each step.

The agent only does this when you ask. The instructions of your project (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) take precedence over the skill.

## The three variants

| | Claude Code | Codex | Gemini (Antigravity) |
|---|---|---|---|
| Folder in this repository | [`claude/`](claude) | [`codex/`](codex) | [`gemini/`](gemini) |
| Where it is installed | `~/.claude/skills/aiguillage` | `~/.codex/skills/aiguillage` | `~/.agents/skills/aiguillage` |
| How you call it | `/aiguillage` | `$aiguillage` | `/aiguillage` |
| Models in the table | `fable`, `opus`, `sonnet`, `haiku` | `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` | `pro`, `flash`, `flash_lite` |
| Modes `low`, `medium`, `high` | yes | no, a single table | yes |
| Effort set per step | yes | yes | no |
| Per-project settings | `.claude/aiguillage.md` | `.codex/aiguillage.md` | `.agents/aiguillage.md` |

The Claude Code variant is the most complete: it also reports what each sub-agent consumed, and its table comes with price benchmarks.

The Gemini variant names the sub-agent tool of Antigravity (`invoke_subagent`). Gemini CLI also finds the skill in `~/.agents/skills`.

## Install

Each variant needs a tool whose agent can start sub-agents and choose their model.

```sh
git clone https://github.com/Kimmyungetouh/aiguillage.git
cd aiguillage
```

Then copy the variant of your tool.

**Claude Code**

```sh
mkdir -p ~/.claude/skills/aiguillage
cp -R claude/. ~/.claude/skills/aiguillage/
```

**Codex**

```sh
mkdir -p ~/.codex/skills/aiguillage
cp -R codex/. ~/.codex/skills/aiguillage/
```

**Gemini (Antigravity)**

```sh
mkdir -p ~/.agents/skills/aiguillage
cp -R gemini/. ~/.agents/skills/aiguillage/
```

To make the skill available in one project only, copy it into the project instead: `.claude/skills/aiguillage` for Claude Code, `.agents/skills/aiguillage` for Antigravity.

These folders hold the English version. The French version is in [`fr/`](fr): to install it, use `fr/claude`, `fr/codex` or `fr/gemini` in the commands above. Install one language only, because both versions carry the same skill name.

Start a new session so the tool picks the skill up.

### Update

`routing.md` holds your settings. To update without losing them, copy only the instructions:

```sh
git pull
cp claude/SKILL.md ~/.claude/skills/aiguillage/
```

## Use

The examples use the Claude Code form. With Codex, write `$aiguillage` instead of `/aiguillage`, without a mode.

```text
/aiguillage add a CSV export to the orders page
```

leads the task in the default mode.

```text
/aiguillage high move the payments table to the new schema
```

leads the task in `high` mode.

```text
/aiguillage
```

applies the skill to the task already under way in the conversation.

### The modes

The mode sets how much you pay to be sure of the result. It selects a column of the table: the models, when the review happens, how many agents run in parallel, and how far the agent may move up after failures.

| Mode | For | Claude Code | Gemini |
|---|---|---|---|
| `low` | A prototype, an internal tool, code its tests check easily | `haiku` writes ordinary code, `sonnet` plans and reviews, `opus` only handles delicate pieces and diagnosis | `flash_lite` writes ordinary code, `flash` plans and reviews, `pro` only handles delicate pieces and diagnosis |
| `medium` (default) | Everyday work | `opus` plans and reviews, `sonnet` writes ordinary code | `pro` plans and reviews, `flash` writes ordinary code |
| `high` | When a mistake is expensive | `fable` plans, writes delicate pieces and reviews; each delicate piece is reviewed as soon as it is written | `pro` plans, writes delicate pieces and reviews; each delicate piece is reviewed as soon as it is written |

A delicate piece never goes to the cheapest model, even in `low` mode.

The Codex variant has no modes. Its single table gives the plan, the delicate pieces, the interface design, the review and the diagnosis to `gpt-6.2-astra`, ordinary code to `gpt-6.2-sol`, and searching, running tests and repeated patterns to `gpt-6.1-terra`.

## The routing table

Each variant has a `routing.md` file next to its `SKILL.md`. The agent reads it at every launch. Each line is a step; each cell gives the model for that step, with an effort in the Claude Code and Codex variants.

| Line (Claude Code, Gemini) | Line (Codex) | What it covers |
|---|---|---|
| Plan | Plan | Split the work, order it, spot the risks and the delicate pieces |
| Delicate writing | Delicate writing | Money, security, concurrency, data, public interface, unclear need |
| Ordinary writing | Ordinary writing | The rest of the code, when the plan is clear |
| Mechanical writing | Mechanical writing | A repeated pattern whose first occurrence is validated |
| Interface: design | Interface design | A real mock-up: stylesheet and markup of every screen and state |
| Interface: wiring | Interface wiring | Connect the mock-up: state, calls, navigation, loading, errors |
| Interface: visual check | Visual check | Open the screens in the browser and list the gaps with the mock-up |
| Tests: writing | Writing tests | Choose what to test and the edge cases |
| Tests: running | Running tests | Run, count, report the failures without fixing them |
| Code search | Code search | Find where something is |
| Review | Review | Look for defects in the diff |
| Diagnosis | Diagnosis | Find the cause of a failure that resists, without modifying anything |

And these are the other settings:

| Setting | Meaning | Variants |
|---|---|---|
| Recommended session | The model advised for the main session in each mode | Claude Code, Gemini |
| Review: timing | When the review happens: at the end, or after each delicate piece as well | Claude Code, Gemini |
| Parallel agents | The largest number of sub-agents working at the same time | all |
| Tries before moving up | The number of failures on a piece before moving up to a stronger model | all |
| Move-up ceiling | The strongest model and effort the agent may reach by moving up | Claude Code, Gemini |

## Tune the table

Edit `routing.md` by hand, or ask the agent.

| Command | Effect |
|---|---|
| `/aiguillage config` | Shows the table in force and the default mode, and marks what the project replaces |
| `/aiguillage config mode = high` | Changes the default mode |
| `/aiguillage config low ordinary writing = sonnet medium` | Changes one cell of the table |
| `/aiguillage config project <change>` | Writes the change in the settings file of the current project |

With Gemini a cell holds a model only: `/aiguillage config low ordinary writing = flash`.

With Codex there is no mode: `$aiguillage config ordinary writing = gpt-6.2-sol high`, and `$aiguillage config project parallel agents = 2` for one project.

The settings file of a project (`.claude/aiguillage.md`, `.codex/aiguillage.md` or `.agents/aiguillage.md`) holds only the lines it replaces, in the same format as the table. Commit it to share the settings with your team.

The model names in the tables are the ones each tool offered when the tables were written. Replace them with what your tool and your subscription offer.

## Languages

The skills exist in two languages:

- English, in [`claude/`](claude), [`codex/`](codex) and [`gemini/`](gemini). This document describes this version.
- French, in [`fr/`](fr). It is the original, described in [README.fr.md](README.fr.md). Its table is named `repartition.md`, and its line names and `config` commands are in French.

The language of the skill is the language of its instructions and of its `config` commands. You can give the agent your task in any language.

## Limits

- The skill sets the model of the sub-agents it starts, not the model of your session. The session reads everything the sub-agents return, at its own price. Choose the session model before you start a task.
- Delegating has a cost: each sub-agent reads the files again, and each handover loses some detail. This is why small tasks stay in the session.
- The tables are reasoned settings, not measured ones. The Claude Code variant reports what each sub-agent consumed so you can adjust the table on facts.
- The price benchmarks in `claude/routing.md` carry the date they were recorded. Check them before you rely on them.

## License

[MIT](LICENSE)
