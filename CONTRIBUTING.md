# Contributing

Issues and pull requests are welcome, in English or in French.

## What helps most

- **Measured results.** The tables are reasoned settings, not measured ones. If you ran the skill on real tasks and a line of the table turned out wrong (a model too weak for a step, or more expensive than needed), open an issue with the mode, the step, what happened, and the rows of your journal or the output of `/aiguillage config journal`.
- **Model names.** Tools rename and replace their models. If a table names a model your tool no longer offers, say which one replaced it.
- **Another tool.** A variant for a tool that can start sub-agents and choose their model goes in its own folder, next to `claude/`, `codex/` and `gemini/`, with its French version under `fr/`.

## Changing a skill

- A skill is a set of instructions read by a model, so try your change in a real session before you propose it, and say in the pull request which tool and which task you used.
- The three variants follow the same method. When a change concerns the method (how a task is gauged, how a step is handed over, when to move up), apply it to the three variants, or say which ones you left aside and why.
- Keep what is specific to a tool in its own variant: the name of the sub-agent tool, the model names, the settings file of a project.
- The skills exist in English (at the root) and in French (under `fr/`). Apply a change to both languages. If you only write one of them, say so in the pull request and someone will translate.
- If you change a line name in a `routing.md` or a `repartition.md`, update `SKILL.md` in the same folder and the tables in `README.md` or `README.fr.md`.

## Before a pull request

Run the check:

```sh
python3 scripts/check.py
```

It verifies that the six copies of the skill still agree: the line names a `SKILL.md` quotes exist in its table, the French and English files have the same structure and the same values, and each README names every line. The same check runs on every pull request.

## Documentation

`README.md` is in English and `README.fr.md` in French. Change both together.
