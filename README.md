<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="Aiguillage: one track splits into three, towards plan, code and tests" width="830">
  </picture>
</p>

# Aiguillage

[![Check](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml/badge.svg)](https://github.com/Kimmyungetouh/aiguillage/actions/workflows/check.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Français](README.fr.md)

Aiguillage is a skill for coding agents. When you ask for it, the agent leads the work and, when the task is long enough, hands each step (plan, writing, tests, review) to the model best suited to it, following a table you can tune.

One folder works in three tools: Claude Code, Codex and Antigravity. The skill recognizes the tool it runs in and reads the table of that tool.

*Aiguillage* is the French word for the railway points that send each train onto the right track.

## The idea

Every model in a family can write code, but they do not cost the same, and the most expensive one is wasted on reading logs or repeating a pattern. The skill applies one rule:

- the strongest model goes where it reads little and decides a lot: the plan, the review, the diagnosis of a stubborn failure;
- the cheapest model goes where it reads or repeats a lot: searching the code, running the tests, applying a pattern that is already validated.

The aim, on a long task, is to pay the strongest model only where it decides. On any task that is not small, it is also to have the work reviewed by an agent that did not write it. On a task that a strong model finishes alone in a few minutes, this costs more than letting it work alone: you pay for the review. See [With and without the skill](#with-and-without-the-skill).

## Install

The skill needs a tool whose agent can start sub-agents and choose their model. With Claude Code, it needs version 2.1.292 or later, however you install it. Choose one of three ways.

**Claude Code, as a plugin.** Type this in a session:

```text
/plugin install aiguillage --marketplace Kimmyungetouh/aiguillage
```

You call it with `/aiguillage`; the menu shows it as `/aiguillage:aiguillage`. If you installed it with the script before, remove `~/.claude/skills/aiguillage` once your tuned table has moved (see [below](#coming-from-02-or-earlier)): otherwise `/aiguillage` keeps running the old copy.

**Any of the three tools, with `npx skills`** (needs Node.js 22.20 or later). This installs it in the current project; add `-g` for all projects.

```sh
npx skills add Kimmyungetouh/aiguillage
```

**With the script**, for all projects:

```sh
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh
```

It installs the skill for every supported tool found on your machine. To choose, name the tools after `sh -s --` (`claude`, `codex`, or `gemini` for Antigravity):

```sh
curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- claude codex
```

You can read [install.sh](install.sh) before you run it.

Then start a new session, so the tool picks the skill up.

### Update

With the plugin:

```sh
claude plugin marketplace update aiguillage
claude plugin update aiguillage@aiguillage
```

With `npx skills` (add `-g` if you installed it for all projects):

```sh
npx skills update aiguillage
```

With the script, run the same command again.

No update touches your settings: they are not in the folder of the skill.

### Coming from 0.2 or earlier

Run the script once. A table you tuned, in English or in French, moves to `~/.aiguillage/`, and the script tells you where. If you then switch to the plugin, remove `~/.claude/skills/aiguillage`, or `/aiguillage` keeps running that copy.

In a project, the older settings files are no longer read. Move them by hand:

| Older file | New file |
|---|---|
| `.claude/aiguillage.md` | `.aiguillage/claude-code.md` |
| `.codex/aiguillage.md` | `.aiguillage/codex.md` |
| `.agents/aiguillage.md` | `.aiguillage/antigravity.md` |

The `aiguillage-journal.md` of these three folders becomes the single `.aiguillage/journal.md`. If you have a second one, append it to the first; never move it over it. For example, with Claude Code:

```sh
mkdir -p .aiguillage
mv -n .claude/aiguillage.md .aiguillage/claude-code.md
mv -n .claude/aiguillage-journal.md .aiguillage/journal.md
```

## Use

The examples use the Claude Code and Antigravity form. With Codex, write `$aiguillage` instead of `/aiguillage`, without a mode.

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

The instructions of the skill are in English. The agent answers in your language.

### The modes

The mode sets how much you pay to be sure of the result. It selects a column of the table: the models, when the review happens, how many agents run in parallel, and how far the agent may move up after failures.

| Mode | For | Claude Code | Antigravity |
|---|---|---|---|
| `low` | A prototype, an internal tool, code its tests check easily | `haiku` writes ordinary code, `sonnet` plans and reviews, `opus` only handles delicate pieces and diagnosis | `flash_lite` writes ordinary code, `flash` plans and reviews, `pro` only handles delicate pieces and diagnosis |
| `medium` (default) | Everyday work | `opus` plans and reviews, `sonnet` writes ordinary code | `pro` plans and reviews, `flash` writes ordinary code |
| `high` | When a mistake is expensive | `fable` plans, writes delicate pieces and reviews; each delicate piece is reviewed as soon as it is written | `pro` plans, writes delicate pieces and reviews; each delicate piece is reviewed as soon as it is written |

These are the models of the agents: a short task is written by the session. A delicate piece never goes to the cheapest model, even in `low` mode.

Codex has no modes. Its single table gives the plan, the delicate pieces, the interface design, the review and the diagnosis to `gpt-6.2-astra`, ordinary code, the interface wiring and the writing of tests to `gpt-6.2-sol`, and searching, running tests, repeated patterns and the visual check to `gpt-6.1-terra`.

## What the agent does

```mermaid
flowchart TD
    task(["Your task"]) --> gauge{"Gauge"}
    gauge -->|"small"| direct["The session does it itself"]
    gauge -->|"short, but not small"| own["The session writes it, with its tests"]
    own --> suite
    gauge -->|"longer"| search["Find the files"]
    search --> plan["Plan the pieces"]
    plan --> tests["Tests first, when the piece can be tested"]
    tests --> write["Write the pieces, independent ones at the same time"]
    write -->|"pieces that were waiting"| tests
    write -->|"all pieces written"| suite["Run the tools and the full suite"]
    suite --> review["Review by another agent"]
    review --> report(["Report and journal"])
    review -.->|"defects to fix"| fix["Fix, then run the full suite again"]
    fix -.-> review
    write -.->|"two failures"| up["Move up to a stronger model"]
    up -.-> write

    classDef strong fill:#c2410c,stroke:#c2410c,color:#ffffff
    classDef mid fill:#d9480f,fill-opacity:0.22,stroke:#d9480f
    classDef cheap fill:#8c959f,fill-opacity:0.22,stroke:#8c959f
    classDef session fill:none,stroke:#8c959f,stroke-dasharray:4 3
    class plan,review strong
    class tests,write,fix mid
    class search,suite cheap
    class task,gauge,direct,own,up,report session
```

Solid orange is a strong model, tinted orange a middle model, grey the cheapest, and a dashed outline the session itself. These are the colours of the default mode. The steps in detail:

1. **Gauges the task**:
   - *small*: a few lines at a known place, nothing ambiguous. The agent does it itself, because delegating would cost more than the work;
   - *ordinary*: all the rest, typically several files and patterns already in the code;
   - *delicate*: the change itself touches money, security, access rights, personal data, concurrency, the migration or transformation of data, or what others already use of a public interface (adding to it is ordinary). One point is enough, even for a one-line change, and another agent always reviews it.

   A piece is judged on the lines it changes, not on the theme of the task: the code that computes a price is delicate, the page that shows it is ordinary. An unclear need, or a change across many modules, makes the plan delicate, not the pieces.

   For a task that is not small, the first file it writes is `.aiguillage/design.md`: the mode, the category, the design it chose, the one it rejected if there was one, and the main risk. It is there before any code: read it to stop a wrong choice.
2. **Decides who writes, by size**: what the session can finish in about ten answers, tests included, it writes itself, apart from what needs a stronger model, and another agent reviews it. Beyond that size it stays out of the code: sub-agents search, read and write, and the session decides, briefs, checks and reports. Points 3 to 6 are for these longer tasks; for a short one, the session also settles the design and runs the checks.
3. **Plans**: the risks and the design first, then the pieces: their files, what can be reused, when each is finished, which are delicate, and which can be written at the same time.
4. **Writes the pieces**, each by the model of its line in the table, with a brief that names the files to read. Independent pieces are written at the same time.
5. **Builds a user interface in three passes**: a real mock-up of every screen and state, then the wiring, then a visual check in the browser.
6. **Tests**: for a delicate piece the tests are written before the code, and the writer makes them pass before it hands the piece back.
7. **Checks, then has the diff reviewed**: the formatter, lint, types, build, full suite and security tools your project already has go as one list to one cheap agent. Then an agent other than the author reviews the diff against the rules below, never with a weaker model than the author's. Each reported defect is verified before it is fixed, and after a correction the full suite runs again.
8. **Adapts along the way**: after a set number of failures on a piece it moves up to a stronger model, it asks for a read-only diagnosis when the cause is not understood, and it stops and tells you when the ceiling fails too.
9. **Reports**: what is done and verified, what remains, and which model handled each step. It then adds the run to the journal.

The agent only does this when you ask. The instructions of your project (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) take precedence over the skill.

## The rules for the code

The session and its agents follow the same 16 rules; a small task skips the first two. When two rules conflict, the order is security, then correctness, then simplicity, then speed.

| Part | What the rules ask |
|---|---|
| Design | Four questions about the risks before writing. The pattern your project already uses, or else two or three designs compared, then the simplest safe one, written down with the reason before any code. No pattern for a problem you do not have yet. |
| Simplicity | Code that passes its tests, says what it means, repeats nothing and has few parts. One change does one thing. |
| Security | Access refused by default and checked for each object. Outside input checked, never pasted. No secret in the code. Proven libraries. Errors that refuse and reveal nothing. Limits on what can be repeated. Money that is exact and traced. |
| Proof | Tests that attack the change. A second look at the diff. Nothing hard to undo without your agreement. |

The full text is in [`rules.md`](skills/aiguillage/rules.md). The rules are picked from the [OWASP Top 10](https://owasp.org/Top10/2025/), the [OpenSSF guide for AI code assistants](https://best.openssf.org/Security-Focused-Guide-for-AI-Code-Assistant-Instructions), [CodeGuard](https://github.com/project-codeguard/rules), [Google's engineering practices](https://google.github.io/eng-practices/), the [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/), [Kent Beck's rules of simple design](https://martinfowler.com/bliki/BeckDesignRules.html) and the [principles of Saltzer and Schroeder](https://web.mit.edu/Saltzer/www/publications/protection/Basic.html).

The session reads them at every run and copies the ones that apply into the brief of each agent, the reviewer included. The rules of your project come first. When one of them lowers security, the agent tells you and asks before it follows it.

## The three tools

| | Claude Code | Codex | Antigravity |
|---|---|---|---|
| Where the script installs it | `~/.claude/skills/aiguillage` | `~/.codex/skills/aiguillage` | `~/.agents/skills/aiguillage` |
| How you call it | `/aiguillage` | `$aiguillage` | `/aiguillage` |
| Models in the table | `fable`, `opus`, `sonnet`, `haiku` | `gpt-6.2-astra`, `gpt-6.2-sol`, `gpt-6.1-terra` | `pro`, `flash`, `flash_lite` |
| Modes `low`, `medium`, `high` | yes | no, a single table | yes |
| Effort set per step | yes | yes | no |
| Name of the table | [`claude-code.md`](skills/aiguillage/routing/claude-code.md) | [`codex.md`](skills/aiguillage/routing/codex.md) | [`antigravity.md`](skills/aiguillage/routing/antigravity.md) |

The skill changes neither the model nor the effort of your session. For a task that is not small, its report tells you, once in the conversation, when one of them is above what the table recommends: the effort in Claude Code, the model in Claude Code and Antigravity. Both weigh on every answer of the session.

## The routing table

The agent reads the table of its tool at every run, then your settings. Each line is a step; each cell gives the model for that step, with an effort in Claude Code and Codex. The three tables have the same lines.

| Line | What it covers |
|---|---|
| Plan | Split the work, order it, spot the risks and the delicate pieces |
| Delicate writing | The lines that touch money, security, personal data, concurrency, data migration or a public interface already in use |
| Ordinary writing | The rest of the code, when the plan is clear |
| Mechanical writing | A repeated pattern whose first occurrence is validated |
| Interface: design | A real mock-up: stylesheet and markup of every screen and state |
| Interface: wiring | Connect the mock-up: state, calls, navigation, loading, errors |
| Interface: visual check | Open the screens in the browser and list the gaps with the mock-up |
| Tests: writing | Choose what to test and the edge cases |
| Tests: running | Run, count, report the failures without fixing them |
| Code search | Find where something is |
| Review | Look for defects in the diff |
| Diagnosis | Find the cause of a failure that resists, without modifying anything |

And these are the other settings:

| Setting | Meaning | Tools |
|---|---|---|
| Default mode | The mode used when you name none | Claude Code, Antigravity |
| Recommended session | The model and effort advised for the main session in each mode | Claude Code, Antigravity |
| Review: timing | When the review happens: at the end, or after each delicate piece as well | all |
| Parallel agents | The largest number of sub-agents working at the same time; `0` keeps all the work in the session, apart from the review of a delicate change | all |
| Tries before moving up | The number of failures on a piece before moving up to a stronger model | all |
| Move-up ceiling | The strongest model and effort the agent may reach by moving up | all |
| Journal | Whether each run leaves its design and its journal in the project: `on` or `off` | all |

## Tune the table

Ask the agent, or write your settings file by hand.

| Command | Effect |
|---|---|
| `/aiguillage config` | Shows the table in force and the default mode, and marks what your settings and the project replace |
| `/aiguillage config mode = high` | Changes the default mode |
| `/aiguillage config low ordinary writing = sonnet medium` | Changes one cell of the table |
| `/aiguillage config parallel agents = 2` | Changes one of the other settings |
| `/aiguillage config project <change>` | Makes the change for the current project only |
| `/aiguillage config journal` | Shows what the journal says about each step and model |
| `/aiguillage config journal = off` | Stops keeping the design and the journal of each run |

With Antigravity a cell holds a model only: `/aiguillage config low ordinary writing = flash`. With Codex there is no mode: `$aiguillage config ordinary writing = gpt-6.2-sol high`.

A change is written outside the folder of the skill, in a file named after your tool (`<tool>` is `claude-code`, `codex` or `antigravity`):

| File | Applies to |
|---|---|
| `~/.aiguillage/<tool>.md` | All your projects |
| `.aiguillage/<tool>.md`, at the root of a project | This project, after `config project` |

The file of the project wins over yours, and yours wins over the table. It holds only the lines it replaces, in the format of the table. With Codex there is a single column, `every run`. Commit the file of a project to share it with your team.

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

The model names in the tables are the ones each tool offered when the tables were written. Replace them, in your settings, with what your tool and your subscription offer: `config` accepts the models listed at the top of the table, and any other one the tool offers. The list goes from the cheapest to the strongest: this is the order in which a failing piece moves up. A model outside the list has no rank, so its piece moves up by effort only. When a model of the table is missing in your tool, the agent takes the closest one and says so in its report.

## Measure

The tables are reasoned settings, not measured ones. To tune them on facts, three things help.

### The journal

After each run the agent adds to `.aiguillage/journal.md`, in the project, one row per sub-agent and one for the session. The file is the same for the three tools. Next to it, `.aiguillage/design.md` keeps the design of each run and the reason for it.

| Column | Meaning |
|---|---|
| `Date`, `Task`, `Mode`, `Step`, `Model`, `Effort` | What ran |
| `Tries` | How many times the agent was put to work on its piece |
| `Corrected for` | Why the piece could not be kept as first returned: `tests`, `review`, `brief` or `user` |
| `Defects` | Defects the review confirmed; for a reviewer, confirmed out of reported |
| `Tokens`, `Duration` | When the tool reports them |
| `Result` | `ok` accepted as first returned, `fixed` after corrections, `failed`, or `moved up` |

`/aiguillage config journal` reads it and shows these figures for each step and model. It points out the cells the facts argue against and changes nothing. Older journals are still read.

The journal holds what each sub-agent reports, not what the main session consumed. Commit it to share the measurements with your team, or add it to your `.gitignore`. The same goes for the design file, which describes the risks of your project.

### The real consumption

With Claude Code, `scripts/measure.py` reads the transcripts that Claude Code keeps on your machine and gives the real figures of a run, the main session included: tokens, cache, cost at the prices of the table, and time, for the session and for each agent. It writes nothing and sends nothing. It needs Python 3.7 or later, with nothing else to install; the skill itself works without Python.

```sh
python3 ~/aiguillage/scripts/measure.py
python3 ~/aiguillage/scripts/measure.py --list
```

The first command measures the last run of the skill in this project, the second lists the sessions of the project. The output is Markdown. Here is the main table of a run and the line that follows it, on a made-up session: the figures are an example, not a measurement.

| Step             | What            | Model  | Effort | Calls | Input | Cache write | Cache read | Output |   Cost |    Time |
|------------------|-----------------|--------|--------|------:|------:|------------:|-----------:|-------:|-------:|--------:|
| Session          |                 | opus   | high   |    52 |   104 |     201,000 |  3,420,000 | 26,800 |  $2.23 |  19 min |
| Code search      | order export    | haiku  | low    |     9 |    18 |      41,000 |    210,000 |  3,900 | $0.009 |    50 s |
| Tests: writing   | export cases    | sonnet | medium |    14 |    28 |      52,000 |    455,000 |  8,200 | $0.258 | 3.0 min |
| Ordinary writing | export endpoint | sonnet | medium |    31 |    62 |      88,000 |  1,640,000 | 24,500 | $0.629 | 7.0 min |
| Tests: running   | full suite      | haiku  | medium |     6 |    12 |      39,000 |    120,000 |  2,100 | $0.007 |    40 s |
| Review           | export diff     | opus   | high   |    10 |    20 |      61,000 |    380,000 |  7,400 | $0.529 | 2.5 min |
| Total            |                 |        |        |   122 |   244 |     482,000 |  6,225,000 | 72,900 |  $3.66 |         |

The session itself is 61% of the cost ($2.23 of $3.66).

The script now counts the cache at the real price of each model; earlier versions overestimated, so do not compare their figures with new ones.

Run it from the folder of the project you worked in, or name that folder with `--project`. `~/aiguillage` stands for your clone of this repository. The skill starts the name of each agent with the name of its line in the table: this is how the script tells the steps apart. The costs are API prices: under a subscription they serve to compare runs, they are not a bill.

### With and without the skill

Neither the journal nor one measure says what a task would have cost without the skill. The suite in [`evals/`](evals/README.md), made for `claude plugin eval`, has two parts: behaviour cases, which cost about one dollar, and a comparison of the same tasks with and without the skill. The comparison costs several dollars, paid by whoever runs it:

```sh
python3 evals/compare.py --max-cost 15
```

Our first runs with an Opus session, one per side on two tasks of a small project, cost about three times as much with the skill, which divided these tasks. It no longer divides short ones: the three runs made since cost a little under twice as much as without it. All of them passed the hidden tests, with the skill or without. The review confirmed defects in every run, most of them minor. Long tasks are not measured yet. A few runs prove little: the same model does not write the same code twice.

## Limits

- The skill sets the model of the sub-agents it starts, not the model nor the effort of your session. Yet the session is often the largest part of the cost: it reads the whole conversation again at each answer. Choose its model before you start a task; its effort can be lowered at any time.
- Delegating has a cost: a sub-agent takes several answers of the session (its brief, its report, its diff) on top of its own work, and each handover loses some detail. This is why what the session can finish quickly stays in the session.
- The tables are reasoned settings, not measured ones. The journal is there to correct them: see [Measure](#measure).
- The rules and the review lower the risk; they do not replace a security audit. They guide the agents, they do not block them: what must never happen needs a permission setting or a hook of your tool. The skill installs no security tool: it runs the ones your project has.
- The price benchmarks in [`claude-code.md`](skills/aiguillage/routing/claude-code.md) carry the date they were recorded. Check them before you rely on them.
- Gemini CLI finds the skill in `~/.agents/skills`, the folder of Antigravity, but it is not tested.

## Contributing

A rule is changed in one file, and measured results help most. See [CONTRIBUTING.md](CONTRIBUTING.md), in English or in French.

## License

[MIT](LICENSE)
