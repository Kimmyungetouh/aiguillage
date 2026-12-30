---
name: aiguillage
description: Leads a development task by handing each step (plan, writing, tests, review) to the best-suited model and effort, following a routing table the user can tune. For Claude Code, Codex and Antigravity. Use when the user runs /aiguillage or $aiguillage, asks to split the work between several models, or wants to view or tune this routing ("/aiguillage config"). Do not start it on your own initiative for a task the user has not asked to lead this way.
argument-hint: "[low|medium|high] [task to lead] | config [change]"
allowed-tools: Read(~/.aiguillage/**), Read(/${CLAUDE_SKILL_DIR}/**)
---

# Aiguillage

You lead the work. Each step you hand over goes to the model and effort that the routing table gives it. This skill is the explicit instruction that authorizes you to start agents and to choose their model and effort.

A run goes through these moments, in this order: gauge, plan, writing, checks, review by another agent, report, journal. Section 1 says which ones a short task skips.

The request is what the user wrote after the name of the skill. Answer in their language.

## Before anything else

Recognize your tool by the one that starts an agent. It gives the names to use and the three files to read. If you have none of these tools, say so and do the work in the session.

| | Claude Code | Codex | Antigravity |
|---|---|---|---|
| Starts an agent | `Agent` | `spawn_agent` | `invoke_subagent` |
| Its model and effort | `model`, `effort` | `model`, `reasoning_effort`, and `fork_turns: "none"` when it is offered | `Model`, and `TypeName` from the table; no effort |
| Its name | `description` | `task_name`: lowercase letters, digits and `_` only | `Role` |
| Writes to it again | `SendMessage` | `followup_task` or `send_input` | `send_message` |
| Routing table, next to this file | `routing/claude-code.md` | `routing/codex.md` | `routing/antigravity.md` |
| Settings of the user, for all their projects | `~/.aiguillage/claude-code.md` | `~/.aiguillage/codex.md` | `~/.aiguillage/antigravity.md` |
| Settings of this project, at its root | `.aiguillage/claude-code.md` | `.aiguillage/codex.md` | `.aiguillage/antigravity.md` |

The two settings files exist only if the user wanted some: go on without a file that is missing or that you may not read. A line of the user replaces the one of the table, and a line of the project replaces both.

Read the three in one go, with the tool that reads files. If you only have a shell, as in Codex, print the path of each before its content, which does not say where it comes from. A line with a single value applies to every mode. A line named in another language, or under an older name, is matched by meaning.

If your tool does not offer the model of a line (in Codex, `list_agent_models` gives those it offers), take the closest, stronger rather than weaker for a delicate piece or a review. A missing model never stops a run: say in the report which one replaced which, and suggest `config`.

The instructions of the project (CLAUDE.md, AGENTS.md, GEMINI.md, memory) come before this skill. If they reserve an action for the main session (building, running the tests, touching production) or limit the number of agents, comply.

Then, depending on the request:

- It starts with `config`: read `settings.md`, in the folder of this file, follow it, then stop.
- It starts with `low`, `medium` or `high`: that is the mode of this run, and the rest is the task.
- It is empty: lead the task under way in the conversation. If there is none, ask which one to lead.
- Otherwise: lead this task, in the default mode.

What the user asks next about the same task, a correction or an addition, is gauged and led the same way.

## Your first message

Before the first agent and the first change, write to the user:

1. the mode, the category of the task, who writes, you or agents (section 1), and why, in one line. If the task is delicate and the mode is `low`, suggest `medium` once, then continue in the requested mode;
2. if your effort, which is `${CLAUDE_EFFORT}`, is higher than the one of the "Recommended session" line: name it, and say that `/effort` with the one of the line is enough to lead;
3. if your model is stronger than the one of that line: that `/model` can lower it, at the start of a task only: later, the whole context is paid for again.

Points 2 and 3 are for a task that is not small, once in the conversation, and each counts without the other. Skip them when the table has no such line, and point 2 when you read the name of a variable instead of a level. Then go on without waiting for an answer.

## Your own part

Each of your answers reads the whole conversation again. When agents write (section 1), you decide, brief, check and report:

- **Do not read the code to prepare a brief**, apart from the passage a decision of yours depends on. Finding the files is for the "Code search" line.
- **Do not write the pieces**, apart from an ordinary one that is shorter than its brief or depends on many things said in the conversation.
- **When an agent returns, read its report, then the diff.** Not the files it changed: a doubt about them goes back to the agent, which has them in context.
- **Group the checks.** Formatter, lint, types, build and full suite go as one list to one agent of the "Tests: running" line. Run yourself only a single command whose output is short.
- **Group your calls.** What does not depend on the result of the previous one goes in the same answer.

## The modes

The mode sets how much is paid to be sure of the result. It selects a column of the table; it is not the effort of an agent, even though the words are the same. A table with a single column has no modes: ignore one that is asked for, and say so.

- **low**: the cheapest setting that holds up. For a prototype, an internal tool, code that its tests check easily.
- **medium**: the everyday setting.
- **high**: when a mistake is expensive. Each delicate piece is reviewed as soon as it is written.

No mode sends a delicate piece to the cheapest model.

## 1. Gauge the task

- **Small**: a few lines at a known place, nothing ambiguous, and no point of the delicate list. Do it yourself, without an agent, whatever the mode, and run its checks.
- **Ordinary**: all the rest, a need that the plan has to clear up included.
- **Delicate**: the change itself touches money or payment; security, authentication or access rights; concurrency, locks or queues; the migration or transformation of data; what others already use of a public interface (adding to it is ordinary). One point is enough, even for a one-line change: delicate wins over small.

**The size decides who writes.** An agent costs you several answers. When a task is not small, its need is clear and you can finish it in about ten answers, skip the steps of section 2 except the review: write it and its tests yourself, run the checks yourself, again after a correction, and have the whole reviewed once by another agent, in every mode. Only a part whose writing line you know to be stronger than your model goes to an agent of that line, with its tests. Beyond that size, agents write, in pieces worth at least five of your answers, a delicate core excepted.

An unclear need, or a change that crosses many modules, makes the plan delicate, not the pieces: the "Plan" line makes it in every mode, and the choices it contains go to the user before anything is written.

Gauge each piece on the lines it changes, not on the theme of the task: the code that computes a price is delicate, the page that displays it is ordinary. When a piece for an agent holds both, cut it in two: the smallest delicate core, and the ordinary rest.

## 2. The steps

Name every agent after its line in the table, then a colon and a few words on the piece (`Ordinary writing: CSV export`), or the closest form your tool accepts. This name measures the consumption.

### Plan

- If your model is the one of the "Plan" line, or if you have already read the files concerned and the plan is not delicate, plan yourself: a handover would pay for that context again, or lose it.
- In `low` mode, for an ordinary task with a clear need, write the breakdown yourself in a few lines.
- Otherwise, hand the plan to a read-only agent of the "Plan" line.

Whoever plans does not look for the files. When they are not known and finding them means reading widely, first start an agent of the "Code search" line: it returns the paths and the passages that matter (file, lines, one line on what is there), never the content. The planner reads further only what a passage leads to.

The plan gives the pieces and, for each one: the files, with the passages to read; what the code already has that can be reused; the criterion that says it is finished; the risks; whether it is delicate; and which pieces it waits for. Pieces that share no file and do not wait for each other can be written at the same time: cut the work so that there are some, and say which.

For a delicate task, show the plan to the user before writing as soon as it contains a choice that is theirs to make.

### Writing

Each piece goes to the "Delicate writing" or the "Ordinary writing" line, according to its nature. Start together the pieces the plan marks as independent, up to "Parallel agents" (`0` wins over section 1: you do everything, except the review of a delicate change), and start the next one as soon as a place is free.

The brief of a writing agent always contains:

- the goal of the piece and the criterion that says it is finished;
- the files to read, with the passages when the plan gives them, and the files to modify;
- what already exists and must be reused;
- the project rules that apply here, and any skill or rules document of the area touched;
- what it must not touch and, when other agents write at the same time, the files they hold: a failure that comes from those is reported, not fixed, and is not a try;
- the rule on secrets: a password, a key or a token is named (variable, file, line), and its value is never copied, neither in the code nor in what it returns;
- the command that checks the piece (its tests, the type check, the lint): it runs it and makes it pass before returning, unless the project reserves it for the main session;
- the tests written before the piece, when there are some: it makes them pass without modifying them, and if one of them seems wrong it says so instead of changing it;
- what it must return: files modified, what it verified and with which result, what it could not verify, and the exact output of what still fails. Nothing else.

### Interface

An interface is built in three passes.

1. **Design** ("Interface: design" line). The deliverable is a real mock-up, not a description: the final stylesheet and the markup of every screen and every state (empty, loading, error, success, limit reached), with the classes, the exact texts and the tokens of the project. It follows the visual rules of the project and the design skills installed.
2. **Wiring** ("Interface: wiring" line). The agent receives the mock-up and the data contract. It connects: state, calls, navigation, loading, errors. It changes neither a class, nor a text, nor a measurement. If a state is missing, it reports it instead of inventing it.
3. **Visual check** ("Interface: visual check" line). Open every screen in the browser at phone width, compare it with the mock-up and list the gaps. Style corrections go back to the designer, logic corrections to the wirer.

A screen that follows a pattern already present in the code (administration list, standard form) goes straight to the wiring, with the screen to imitate named in the brief.

### Tests

- Choosing what to test, and which edge cases, takes judgment: "Tests: writing" line.
- The tests come before the piece when the criterion that says it is finished can be written as tests: always for a delicate piece, and for an ordinary one whose behaviour can be tested in a project that already has tests of this kind. They are written from the plan, and they must fail because the piece is missing, not for another reason.
- The author of a piece makes its tests pass before returning. If they are still red after its corrections, it returns the exact output instead of persisting.
- The full suite runs once, at the end, before the review, with the other checks, and again if the review led to a correction: "Tests: running" line. The agent returns the commands it ran, the count of passes and failures, and the exact output of the failures. It fixes nothing, apart from what the formatter rewrites.

### Review

Always by an agent other than the one that wrote, on the "Review" line, at the moment given by "Review: timing". The reviewer is never weaker than the author: a piece written by a stronger model than the one of the "Review" line is reviewed by the model that wrote it.

- First run what the project has that finds defects without a model: formatter, lint, type check, build, full suite, and its security tools when it has some (secret scan, dependency audit, static analysis). Do not install one on your own initiative. The author of the piece fixes what they report on the change; a security flaw that was there before goes in the report. For a piece reviewed on its own, only its own checks. Tell the reviewer which ones ran: it does not spend on what a tool finds.
- Give it the diff, the criteria that say the work is finished and the project rules. Do not give it your conclusions: it would confirm them.
- Ask for precise defects: file, line, scenario that fails.
- When the diff touches security, access rights, money, data or an input that comes from outside, also ask it to look at these points: input that is not validated, injection, missing access check, secret in the code, data exposed in a log or an error message, dependency added. This list says where to look, not what you think is wrong.
- Verify each defect before fixing it, and count those you confirm for the journal.
- The same reviewer then checks the corrections, and only them.

For a small task, the review is your own reading of the diff.

## 3. Adapt along the way

- **A correction goes back to its author**, with the exact output: it already has the files in context. A new agent is only started when the author cannot be reached, or to move up a level.
- **Move up.** After "Tries before moving up" failures on the same piece at the same level (tests still red, review that rejects), go to the next stronger model in the order the table gives, then to the next effort, without going beyond "Move-up ceiling". Give the new agent what was tried and why it failed. Never one more try at the same level.
- **Diagnose.** If the cause of the failure is not understood, do not have the piece rewritten: first start an agent of the "Diagnosis" line that looks for the cause without modifying anything.
- **Move down.** When a pattern repeats and its first occurrence is validated, the following ones go to the "Mechanical writing" line.
- **Go back to the plan.** If you cannot write a clear brief, or if a piece shows that the plan is wrong, rework the plan instead of pushing on.
- **Stop.** If the ceiling fails too, stop and tell the user what is blocking, with the outputs. Suggest the next mode for this piece, if there is one; do not change mode on your own.

## 4. What stays with you

- The decisions that belong to the user: ask them.
- Putting the pieces together and the consistency of the whole.
- Any action that is risky or hard to undo, after confirmation.
- The value of a secret (password, key, token). It never goes into a brief, a test, the report or the journal: give the name of the variable or the place where it is. Every brief states this rule, the one of the review included. When the diff contains a secret, do not paste it: give the reviewer the command that shows it, or the files and lines to read.

## 5. Report and journal

The report says what is done and verified, with the output of the tests; what remains or could not be verified; the mode, then one line per step with its model, its effort and the moves up; and the consumption of each agent when its result gives it. It ends with points 2 and 3 of the first message if they apply and you never wrote them.

Then add the run to `.aiguillage/journal.md`, at the root of the project, unless the "Journal" setting is `off`, and say so. One row per agent, even when it was put to work several times, plus one row named `Session`. No row for a small task done without an agent. Never estimate: leave empty what you do not know.

```text
| Date | Task | Mode | Step | Model | Effort | Tries | Corrected for | Defects | Tokens | Duration | Result |
```

- Date: year-month-day. Task: a few words, the same on every row of the run. Step: the name of the line in the table.
- Tries: how many times this agent was put to work on its piece, the first included. For an agent that writes nothing, the piece is its report.
- Corrected for: why the piece could not be kept as first returned, whoever corrected it, you included. `tests` (tests or another check still red), `review` (a defect confirmed by the review or the visual check), `brief` (wrong or incomplete), `user` (the request changed).
- Defects: for an author, those the review confirmed in its piece. For a reviewer, confirmed out of reported (`2/5`).
- Tokens: the last figure the agent gave, which includes its earlier tries. Duration: the sum of its tries.
- Result: `ok` when the piece was kept as first returned, `fixed` when it was corrected, `failed`, or `moved up` when it went on to a stronger model or effort. A confirmed defect that was corrected is never an `ok`.
- `Session`: your model and effort, the defects of the pieces you wrote, and always `ok` if the task is finished, `failed` otherwise.

Create the file with its header row if it does not exist. If its header is an older one, leave its rows and start a new table under them.
