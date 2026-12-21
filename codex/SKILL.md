---
name: aiguillage
description: Split the steps of a development task between the Codex models and tune this routing. Use when the user invokes $aiguillage, asks to hand the work to several models, or wants to view or change the routing table.
---

# Aiguillage

Read the [routing table](routing.md) next to this file. At the root of the target repository, overlay the lines of `.codex/aiguillage.md` if that file exists. Outside a repository, use the target working directory. The instructions that apply to the project and the limits of the session keep priority.

With `$aiguillage config`, go straight to the settings. With `$aiguillage` alone, take up the task under way, or ask which one to lead if the conversation contains none. With `$aiguillage <task>`, lead the task given.

## Choose who does the work

Announce in one sentence the difficulty and its reason. For a small task whose target and result are clear, make the change, the verification and the review in the main session. An ordinary task is split along the patterns already present in the code. Treat as delicate the pieces that touch payments, access rights, concurrency, migrations, a public contract or an ambiguous need. Reassess the difficulty of each piece.

For each delegated step, explicitly ask the native `spawn_agent` tool for the model and the effort of its line. In Codex, the fields are `model` and `reasoning_effort`. When the tool offers `fork_turns`, choose `"none"` to pass these settings and provide a self-contained brief. Keep in the session a piece that depends heavily on the conversation. You can also do the plan or the design there when its model and effort are suitable. The skill does not change the settings of the main session.

The brief gives the expected result, the criterion that says the work is finished, the files to read or modify, the code to reuse, the rules of the project and the command that checks the piece. The agent runs this command and makes it pass before returning, unless the project reserves it for the main session. It returns its changes, its verifications with their result, the exact output of what still fails and what remains uncertain. The main session assigns all the pieces. Run in parallel only independent work that touches distinct files, within the limit of the setting and of the slots available. If delegation or a model is missing, report the limit and continue in the session when the request allows it. If the user requires a specific model, ask for their choice before replacing it.

## Lead the steps

- The **plan** splits the work, identifies the files, the dependencies, the risks and the criteria that say each piece is finished. When the files concerned are not known and finding them means reading widely, the code search line finds them first and returns the paths and the passages that matter, never the content; the plan is built from these passages. Present before the writing the decisions that belong to the user.
- To **write**, assign each piece to the ordinary or the delicate line. Once the first occurrence of a pattern is verified, the repetitions can go to mechanical writing. Targeted search in the code has its own line.
- For a **new interface**, the designer provides the markup and the styles usable for the screens and states concerned, with the texts and the conventions of the project. The wiring connects the data, the actions, the navigation and the errors while preserving this mock-up. A missing state goes back to the designer. If an existing screen already serves as a model, give its reference and go to the wiring. The visual check compares the rendering with the mock-up in the browser, in particular at phone width. Return the visual gaps to the designer and the behaviour defects to the author of the wiring.
- For the **tests**, separate choosing the cases and writing them from running them. Write the tests before the piece when the criterion that says it is finished can be written as tests: always for a delicate piece, and for an ordinary piece whose behaviour can be tested in a project that already has tests of this kind. They must fail because the piece is missing, not for another reason. The author of the piece makes them pass without modifying them, and reports a test that seems wrong instead of changing it. Verify each piece when you integrate it. The running agent reports the command, the summary and the relevant output of the failure. The main session itself runs the builds or tests that the project reserves for it.
- For the **review** of a delegated piece or of an ordinary or delicate task, hand the diff to an agent other than the author. First run what the project has that finds defects without a model (formatter, lint, type check, build, full suite) and have the author fix what they report: the reviewer receives a diff that passes them and is told which ones ran. Give it the criteria that say the work is finished and the rules that apply. Let it form its own conclusions. Verify each report from the file, the line and the scenario that fails. If the session must also do the review, say so. The reviewer is never weaker than the author: a piece written by a stronger model than the one of the review line is reviewed by the model that wrote it.

When the cause of a failure remains unknown, ask for a read-only diagnosis before any new writing. If the brief no longer allows a verifiable result to be defined, rework the plan. After the configured number of unsuccessful tries on the same piece at the same level, follow the move-up order given in the table. Pass on the attempts and the observations. At the highest level available, report the blockage with the relevant output. A missing permission is handled at the level of the session.

The main session puts the results together, verifies the whole and takes charge of the actions that need the user's agreement. In the final report, give the results of the tests and the limits met. For each step actually carried out, say who did it, the model and the effort used when they are known, and the changes of level.

After the final report, unless the "Journal" setting is `off`, add the run to `.codex/aiguillage-journal.md` in the project, creating the file with its header row if needed. Write one row per agent started and one for the session, with the columns Date, Task, Step, Model, Effort, Tries, Tokens, Duration and Result. Leave empty what the result of the agent does not give, and never estimate. Result is `ok`, `failed`, or `moved up` when the piece went on to a stronger model. A small task done without an agent adds no row.

## Tune the routing

- `$aiguillage config` shows the table and the limits in force. Mark the lines that come from the project. This is done read-only, in the main session.
- `$aiguillage config ordinary writing = gpt-6.2-sol high` changes this line in the global `routing.md` file next to this skill.
- `$aiguillage config project parallel agents = 2` writes only the requested override in `.codex/aiguillage.md` of the project. Create this file if needed. Use the same line names and the same line format as in the global table.
- `$aiguillage config journal` reads the journal of the project and shows, for each step and model, the number of agents, the failures, the moves up and the tokens. Point out the lines the facts argue against. Change nothing.

Recognize the line names without regard to case. Before writing anything, check the step, the model and its effort against what the delegation tool of this session offers. Show the available choices if a value is unknown and keep the existing settings. The two limits are integers, at least zero for the parallel agents (zero keeps the work in the session) and one for the tries. "Journal" is `on` or `off`. Preserve the other lines and comments. After a change, show the saved line and its scope, then finish.
