# Contributing

Issues and pull requests are welcome, in English or in French.

## What helps most

- **Measured results.** The tables are reasoned settings, not measured ones. If you ran the skill on real tasks and a line of the table turned out wrong (a model too weak for a step, or more expensive than needed), open an issue with the mode, the step, what happened, and the consumption the agent reported.
- **Model names.** Tools rename and replace their models. If a table names a model your tool no longer offers, say which one replaced it.
- **An English version of the skills.** The skill files are in French. A translation must keep the three variants working, so say how the line names of the `config` commands are handled.
- **Another tool.** A variant for a tool that can start sub-agents and choose their model goes in its own folder, next to `claude/`, `codex/` and `gemini/`.

## Changing a skill

- A skill is a set of instructions read by a model, so try your change in a real session before you propose it, and say in the pull request which tool and which task you used.
- The three variants follow the same method. When a change concerns the method (how a task is gauged, how a step is handed over, when to move up), apply it to the three variants, or say which ones you left aside and why.
- Keep what is specific to a tool in its own variant: the name of the sub-agent tool, the model names, the settings file of a project.
- If you change a line name in a `repartition.md`, update `SKILL.md` in the same variant and the tables in `README.md` and `README.fr.md`.

## Documentation

`README.md` is in English and `README.fr.md` in French. Change both together.
