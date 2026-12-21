---
name: aiguillage
description: Leads a development task by handing each step (plan, writing, tests, review) to the best-suited model and effort, following a tunable routing table with three modes (low, medium, high). Use when the user runs /aiguillage, asks to split the work between several models, or wants to tune this routing ("/aiguillage config"). Do not start it on your own initiative for a task the user has not asked to lead this way.
argument-hint: "[low|medium|high] [task to lead] | config [change]"
---

# Aiguillage

Request: $ARGUMENTS

You lead the work; you do not do everything yourself. Each step goes to the model and effort that the routing table assigns to it for the current mode. This skill is the explicit instruction that authorizes you to pass `model` and `effort` to the agents you start.

## Before anything else

1. Read `${CLAUDE_SKILL_DIR}/routing.md`.
2. If the project contains `.claude/aiguillage.md`, its lines and its default mode replace those of the table. A line that gives only one model and one effort applies to the three modes.
3. The project's instructions (CLAUDE.md, AGENTS.md, memory) come before this skill. If they reserve an action for the main session (building, running the tests, touching production) or limit the number of agents, you comply.

Depending on the request:

- It starts with `config`: go to "Settings", then stop.
- It starts with `low`, `medium` or `high`: that is the mode of this run, and the rest is the task.
- It is empty: apply the skill to the task under way in the conversation. If there is none, ask which task to lead.
- Otherwise: it is the task to lead, in the default mode.

## The modes

The mode sets how much is paid to be sure of the result. It selects a column of the table: the models, the efforts, when the review happens, the number of parallel agents and the move-up ceiling. It is not the effort of an agent, even though the words are the same.

- **low**: the cheapest setting that holds up. Haiku writes the ordinary code, sonnet plans and reviews, opus only serves for the delicate pieces and the diagnosis. For a prototype, an internal tool, code that its tests check easily.
- **medium**: the everyday setting. Opus plans and reviews, sonnet writes the ordinary code.
- **high**: when a mistake is expensive. Fable plans, writes the delicate pieces and reviews; each delicate piece is reviewed as soon as it is written.

In the three modes, the rule is the same: the strongest model of the mode goes where it reads little and decides a lot (plan, review, diagnosis), the cheapest goes where it reads or repeats a lot (search, running the tests, repeated patterns).

The mode never lowers the guard on a delicate piece: even in `low`, it goes to the "Delicate writing" line, not to haiku.

Announce the mode in one line at the start. If the task is delicate and the mode is `low`, say so once and suggest `medium`, then continue in the requested mode.

## 1. Gauge the task

Tell the user, in one line, which category you put it in and why.

- **Small**: a few changes, known target, nothing ambiguous. Do it yourself, without an agent, whatever the mode. Delegating would cost more than the work.
- **Ordinary**: several files, a clear need, patterns already present in the code.
- **Delicate**: at least one of these points. Money or payment. Security, authentication, access rights. Concurrency, locks, queues. Migration or transformation of data. A public interface that others depend on. An unclear or contradictory need. A change that crosses many modules.

One task can mix ordinary pieces and delicate pieces: the gauge is redone piece by piece at the writing step.

## 2. The steps

### Plan

- If the session has already read the files concerned, plan yourself: that context is paid for, an agent would read it again.
- If the model of the session is the one of the "Plan" line, plan yourself: no handover, no lost context.
- In `low` mode, for an ordinary task, write the breakdown yourself in a few lines, without an agent.
- Otherwise, hand the plan to a read-only agent, with the model and effort of the "Plan" line.

The plan returns: the pieces, the files of each one with the passages to read, the order, what can be reused in the code, the criterion that says a piece is finished, the risks, and which pieces are delicate.

For a delicate task, show the plan to the user before writing as soon as it contains a choice that is theirs to make.

### Writing

One piece at a time. Each piece goes to the "Delicate writing" or "Ordinary writing" line according to its nature.

The brief of a writing agent always contains:

- the goal of the piece and the criterion that says it is finished;
- the files to read, with the passages when the plan gives them, and the files to modify;
- what already exists and must be reused;
- the project rules that apply here, and any skill or rules document of the area touched;
- what it must not touch;
- what it must return: files modified, what it verified, what it could not verify. Nothing else: no file content, no full log.

Keep a piece in the session when it depends on many things said in the conversation: the handover would lose them.

Run pieces in parallel only if they are independent and do not touch the same files, and never beyond "Parallel agents". Otherwise, one after the other.

### Interface

An interface is built in three passes, so that the strongest model of the mode decides what is seen without writing all the code.

1. **Design** ("Interface: design" line). The deliverable is a real mock-up, not a description: the final stylesheet and the markup of every screen and every state (empty, loading, error, success, limit reached), with the classes, the exact texts and the tokens of the project. It follows the visual rules of the project and the design skills installed. If the model of the session is the one of this line, do it yourself.
2. **Wiring** ("Interface: wiring" line). The agent receives the mock-up and the data contract. It connects: state, calls, navigation, loading, errors. It changes neither a class, nor a text, nor a measurement. If a state is missing, it reports it instead of inventing it.
3. **Visual check** ("Interface: visual check" line). Open every screen in the browser at phone width, compare it with the mock-up and list the gaps. Style corrections go back to the designer, logic corrections to the wirer.

A screen that follows a pattern already present in the code (administration list, standard form) skips the design: it goes straight to the wiring, with the screen to imitate named in the brief.

### Tests

- Writing tests takes judgment (what to test, which edge cases): "Tests: writing" line.
- Running the tests and sorting the failures is mechanical: "Tests: running" line. The agent returns the command it ran, the count of passes and failures, and the exact output of the failures. It fixes nothing.
- If the command is known and its output short, run it yourself: an agent would cost more than reading the result.
- If the project reserves building or testing for the main session, run them yourself.

After each piece, run the tests of that piece. The full suite runs once, at the end, before the review.

### Review

Always by an agent other than the one that wrote, with the model and effort of the "Review" line, at the moment given by "Review: timing".

- Give it the diff, the criteria that say the work is finished and the project rules. Do not give it your conclusions: a guided reading confirms what it is told.
- Ask for precise defects: file, line, scenario that fails.
- Verify each defect yourself before fixing. A reviewer is wrong in the same tone as it is right.

For a small task, the review is your own reading of the diff.

## 3. Spend well, in every mode

- **The brief avoids exploration.** An agent that looks for its files spends more on reading than on writing. Give the paths and, when the plan knows them, the passages.
- **What comes back is short.** Everything an agent returns is read again by the session at every following turn, at the price of the session's model.
- **A correction goes back to its author.** As long as the agent that wrote the piece can be reached, send it the failure with the exact output (SendMessage): it already has the files in context. A new agent is only started to move up a level.
- **Bulk reading goes to haiku.** Search, inventory, reading logs: "Code search" and "Tests: running" lines. Do not read large files yourself to prepare a brief.
- **No agent for less than its brief.** If writing the brief takes more than making the change, make the change.

## 4. Adapt along the way

- **Move up.** After "Tries before moving up" failures on the same piece at the same level (tests still red, review that rejects), go to the next model in the order haiku, sonnet, opus, fable, then to the next effort, without going beyond "Move-up ceiling". Give the new agent what was tried and why it failed. Never one more try at the same level.
- **Diagnose.** If the cause of the failure is not understood, do not have the piece rewritten: first start an agent of the "Diagnosis" line that looks for the cause without modifying anything.
- **Move down.** When a pattern repeats and its first occurrence is validated, the following ones go to the "Mechanical writing" line.
- **Go back to the plan.** If you cannot write a clear brief, or if a piece shows that the plan is wrong, the plan is not ready: rework it instead of pushing on.
- **Stop.** If the ceiling of the mode fails too, stop and tell the user what is blocking, with the outputs as evidence. Suggest taking this piece up again in the next mode; do not change mode on your own.

## 5. What stays in the session

- The decisions that belong to the user.
- Putting the pieces together and the consistency of the whole.
- Any action that is risky or hard to undo, after confirmation.
- The final report.

## 6. Report

- What is done and verified, with the output of the tests.
- What remains or could not be verified, said as it is.
- The mode, then one line per step: which model, which effort, and the moves up if there were any.
- The consumption of each agent when its result gives it (tokens, duration). This is what makes it possible to tune the table on facts.

## Settings

- `config` alone: show the table in force and the default mode, pointing out what the project replaces.
- `config mode = <mode>`: change the default mode.
- `config <mode> <step> = <model> <effort>`: change one cell of `${CLAUDE_SKILL_DIR}/routing.md`, then show the changed line. Example: `config low ordinary writing = sonnet medium`. Without a named mode, the change applies to the default mode, and you say so.
- `config project <change>`: write the change in `.claude/aiguillage.md` of the current project, which contains only what it replaces, in the same format as the table.

Accepted modes: `low`, `medium`, `high`. Accepted models: `fable`, `opus`, `sonnet`, `haiku`. Accepted efforts: `low`, `medium`, `high`, `xhigh`, `max`. Refuse any other value and recall these lists.

## Limits to know

- The skill changes neither the model nor the effort of the session: it only sets the agents it starts. Yet the session reads everything that comes back, at its own price. If its model is more expensive than "Recommended session" for the mode, say so once and suggest `/model`, to be done at the start of a task: changing model in the middle of a conversation makes the whole context be paid for once more.
- Delegating has a cost: each agent reads the files again, and each handover loses detail. Splitting the work saves time and money at comparable quality; it does not go beyond what the best model would do alone. This is why the plan and the review go to the strongest model of the mode.
- The table is a reasoned setting, not a measured one. The consumptions in the report say where it is wrong.
