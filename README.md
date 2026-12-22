<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Aiguillage: one track splits into three, towards plan, code and tests" width="830">
  </picture>
</p>

# Aiguillage

[![Check](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml/badge.svg)](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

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

```mermaid
flowchart TD
    task(["Your task"]) --> gauge{"Gauge"}
    gauge -->|"small"| direct["The session does it itself"]
    gauge -->|"ordinary or delicate"| search["Find the files"]
    search --> plan["Plan the pieces"]
    plan --> tests["Tests first, when the piece can be tested"]
    tests --> write["Write the piece until its tests pass"]
    write -->|"next piece"| tests
    write -->|"all pieces written"| suite["Run the tools and the full suite"]
    suite --> review["Review by another agent"]
    review --> report(["Report and journal"])
    review -.->|"defects to fix"| write
    write -.->|"two failures"| up["Move up to a stronger model"]
    up -.-> write

    classDef strong fill:#c2410c,stroke:#c2410c,color:#ffffff
    classDef mid fill:#d9480f,fill-opacity:0.22,stroke:#d9480f
    classDef cheap fill:#8c959f,fill-opacity:0.22,stroke:#8c959f
    classDef session fill:none,stroke:#8c959f,stroke-dasharray:4 3
    class plan,review strong
    class tests,write mid
    class search,suite cheap
    class task,gauge,direct,up,report session
```

Solid orange is a strong model, tinted orange a middle model, grey the cheapest, and a dashed outline the session itself. These are the colours of the default mode. In every mode, a delicate piece is written by a strong model, never by the cheapest. The steps in detail:

1. **Gauges the task** and tells you in one line where it stands:
   - *small*: a few changes, known target. The agent does it itself, with no sub-agent, because delegating would cost more than the work;
   - *ordinary*: several files, a clear need, patterns already in the code;
   - *delicate*: money, security, access rights, concurrency, data migration, a public interface, an unclear need, or a change that crosses many modules. One of these is enough, even for a one-line change, and another agent always reviews it.
2. **Plans**: the pieces, the files of each one, the order, what can be reused, the criterion that says a piece is finished, the risks, and which pieces are delicate. When the files are not known, a cheap search finds them first, so the model that plans reads only the passages that matter.
3. **Writes one piece at a time**, each given to the model of its line in the table, with a brief that names the files to read so the sub-agent does not spend its budget exploring.
4. **Builds a user interface in three passes**: a real mock-up (stylesheet and markup of every screen and state), then the wiring, then a visual check in the browser.
5. **Tests**: choosing what to test goes to a model with judgment. For a delicate piece the tests are written before the code, and the writer makes them pass before it hands the piece back, so a cheaper model corrects itself instead of waiting for the review. Running the full suite and reporting failures goes to the cheapest model.
6. **Runs the tools, then has the diff reviewed**: the formatter, the lint, the type check, the full suite and the security tools your project already has run first, so the reviewer does not spend on what a tool finds. The review is done by a different agent from the one that wrote it, without telling it the author's conclusions, then checks each reported defect before fixing anything. The reviewer is never a weaker model than the author. When the change touches security, money, data or outside input, the reviewer also gets a short list of security points to look at.
7. **Adapts along the way**: after a set number of failures on the same piece it moves up to a stronger model, it asks for a read-only diagnosis when the cause is not understood, it moves repeated patterns down to the cheapest model, and it stops and tells you when the ceiling fails too.
8. **Reports**: what is done and verified, what remains, and which model handled each step. It then adds the run to a journal, so the table can be tuned on facts.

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
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh
```

The script finds the supported tools on your machine (Claude Code, Codex, Gemini or Antigravity) and installs the skill for each of them, in English. Start a new session so the tool picks the skill up.

To choose the tools or the language, add them after `sh -s --`:

```sh
# Claude Code and Codex only
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- claude codex

# The French version
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- --lang fr
```

Both languages carry the same skill name, so installing one replaces the instructions of the other.

### Update

Run the same command again. The instructions are replaced, and your `routing.md`, which holds your settings, is kept.

### By hand

Clone the repository and copy the folder of your tool:

```sh
git clone https://github.com/Kimmyungetouh/aiguillage.git
cd aiguillage
mkdir -p ~/.claude/skills/aiguillage
cp -R claude/. ~/.claude/skills/aiguillage/
```

| Tool | Folder to copy | Destination |
|---|---|---|
| Claude Code | `claude/` | `~/.claude/skills/aiguillage` |
| Codex | `codex/` | `~/.codex/skills/aiguillage` |
| Gemini (Antigravity) | `gemini/` | `~/.agents/skills/aiguillage` |

The French version is in [`fr/`](fr): copy `fr/claude`, `fr/codex` or `fr/gemini` instead.

To make the skill available in one project only, copy it into the project: `.claude/skills/aiguillage` for Claude Code, `.agents/skills/aiguillage` for Antigravity.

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
| Journal | Whether each run is added to the journal of the project: `on` or `off` | all |

## Tune the table

Edit `routing.md` by hand, or ask the agent.

| Command | Effect |
|---|---|
| `/aiguillage config` | Shows the table in force and the default mode, and marks what the project replaces |
| `/aiguillage config mode = high` | Changes the default mode |
| `/aiguillage config low ordinary writing = sonnet medium` | Changes one cell of the table |
| `/aiguillage config project <change>` | Writes the change in the settings file of the current project |
| `/aiguillage config journal` | Shows what the journal says about each step and model |
| `/aiguillage config journal = off` | Stops keeping the journal |

With Gemini a cell holds a model only: `/aiguillage config low ordinary writing = flash`.

With Codex there is no mode: `$aiguillage config ordinary writing = gpt-6.2-sol high`, and `$aiguillage config project parallel agents = 2` for one project.

The settings file of a project (`.claude/aiguillage.md`, `.codex/aiguillage.md` or `.agents/aiguillage.md`) holds only the lines it replaces, in the same format as the table. Commit it to share the settings with your team.

The model names in the tables are the ones each tool offered when the tables were written. Replace them with what your tool and your subscription offer. Each table lists its models from the cheapest to the strongest at its top: this is the list of accepted values, and the order in which a failing piece moves up.

## Measure

The tables are reasoned settings, not measured ones. To tune them on facts, the agent keeps a journal: after each run it adds one row per sub-agent to a file of the project, with the step, the model, the number of tries, the result, and the tokens and duration when the tool reports them.

| Tool | Journal |
|---|---|
| Claude Code | `.claude/aiguillage-journal.md` |
| Codex | `.codex/aiguillage-journal.md` |
| Gemini (Antigravity) | `.agents/aiguillage-journal.md` |

`/aiguillage config journal` reads it and shows, for each step and model, how often the model failed or had to move up. It points out the cells the facts argue against and changes nothing.

The journal does not measure everything: it holds what each sub-agent reports, not what the main session consumed.

### The real consumption

With Claude Code, `scripts/measure.py` reads the transcripts that Claude Code keeps on your machine and gives the real figures of a run, the main session included: tokens, cache, cost at the prices of the table, and time, for the session and for each agent. It writes nothing and sends nothing. It needs Python 3.7 or later, with nothing else to install; the skill itself works without Python.

```sh
python3 ~/aiguillage/scripts/measure.py            # the last run of /aiguillage in this project
python3 ~/aiguillage/scripts/measure.py --list     # the sessions of this project
```

Its output is Markdown. Here is the main table of a run and the line that follows it, on a made-up session: the figures are an example, not a measurement.

| Step             | What            | Model  | Effort | Calls | Input | Cache write | Cache read | Output |   Cost |    Time |
|------------------|-----------------|--------|--------|------:|------:|------------:|-----------:|-------:|-------:|--------:|
| Session          |                 | opus   | medium |    52 |   104 |     201,000 |  3,420,000 | 26,800 |  $2.91 |  19 min |
| Code search      | order export    | haiku  | low    |     9 |    18 |      41,000 |    210,000 |  3,900 | $0.009 |    50 s |
| Tests: writing   | export cases    | sonnet | medium |    14 |    28 |      52,000 |    455,000 |  8,200 | $0.303 | 3.0 min |
| Ordinary writing | export endpoint | sonnet | medium |    31 |    62 |      88,000 |  1,640,000 | 24,500 | $0.793 | 7.0 min |
| Tests: running   | full suite      | haiku  | medium |     6 |    12 |      39,000 |    120,000 |  2,100 | $0.007 |    40 s |
| Review           | export diff     | opus   | high   |    10 |    20 |      61,000 |    380,000 |  7,400 | $0.605 | 2.5 min |
| Total            |                 |        |        |   122 |   244 |     482,000 |  6,225,000 | 72,900 |  $4.63 |         |

The session itself is 63% of the cost ($2.91 of $4.63).

Run it from the folder of the project you worked in, or name that folder with `--project`. `~/aiguillage` stands for your clone of this repository. The skill starts the description of each agent with the name of its line in the table: this is how the script tells the steps apart. The costs are API prices: under a subscription they serve to compare runs, they are not a bill.

### Compare with and without the skill

Neither the journal nor one measure says what the task would have cost without the skill. To know that, do the same task both ways:

1. Choose a task that has tests, and note the commit you start from.
2. From that commit, lead the task with `/aiguillage` in a new session, on its own branch.
3. From the same commit, do the task without the skill in another new session, on another branch.
4. Run the tests on both branches, then compare what the two sessions consumed:

```sh
python3 ~/aiguillage/scripts/measure.py 1a2b3c4d 9f8e7d6c:whole
```

`1a2b3c4d` and `9f8e7d6c` are the starts of the two session ids, as `--list` shows them; `:whole` measures a whole session, for the one that never calls the skill. One task proves little: the same model does not write the same code twice. Compare on several tasks before you change the table.

Commit the journal to share the measurements with your team, or add it to your `.gitignore`.

## Languages

The skills exist in two languages:

- English, in [`claude/`](claude), [`codex/`](codex) and [`gemini/`](gemini). This document describes this version.
- French, in [`fr/`](fr). It is the original, described in [README.fr.md](README.fr.md). Its table is named `repartition.md`, and its line names and `config` commands are in French.

The language of the skill is the language of its instructions and of its `config` commands. You can give the agent your task in any language.

## Limits

- The skill sets the model of the sub-agents it starts, not the model of your session. The session reads everything the sub-agents return, at its own price. Choose the session model before you start a task.
- Delegating has a cost: each sub-agent reads the files again, and each handover loses some detail. This is why small tasks stay in the session.
- The tables are reasoned settings, not measured ones. The journal is there to correct them: see [Measure](#measure).
- The security points of the review lower the risk; they do not replace a security audit. The skill installs no security tool: it runs the ones your project has.
- The price benchmarks in `claude/routing.md` carry the date they were recorded. Check them before you rely on them.

## License

[MIT](LICENSE)
