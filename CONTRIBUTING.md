# Contributing

Issues and pull requests are welcome, in English or in French.

## A rule is changed in one file

| File | What it holds |
|---|---|
| [`skills/aiguillage/SKILL.md`](skills/aiguillage/SKILL.md) | The method, common to the three tools |
| [`skills/aiguillage/rules.md`](skills/aiguillage/rules.md) | The rules for the code, given to the agents that need them |
| [`skills/aiguillage/settings.md`](skills/aiguillage/settings.md) | The `config` commands |
| [`skills/aiguillage/routing/`](skills/aiguillage/routing) | One table per tool: models, efforts, limits |
| `skills/aiguillage/agents/openai.yaml` | The name and description Codex shows |

## What helps most

- **Measured results.** The tables are reasoned settings, not measured ones. If you ran the skill on real tasks and a line of a table turned out wrong (a model too weak for a step, or more expensive than needed), open an issue with the tool, the mode, the step, what happened, and the rows of your journal or the output of `/aiguillage config journal`.
- **Model names.** Tools rename and replace their models. If a table names a model your tool no longer offers, say which one replaced it.
- **A better rule.** Say what it changes in the code an agent writes, and where it comes from. A rule that joins `rules.md` should replace a weaker one: every run reads the whole file. The present ones come from the Threat Modeling Manifesto (1), Google's engineering practices (2, 3, 6, 14, 15), Martin Fowler on Yagni (3), Saltzer and Schroeder (4, 7), Alexis King's "Parse, don't validate" (4), Kent Beck's rules of simple design (5), the OWASP Top 10 (7, 8, 10, 11), the OWASP API Security Top 10 (12), the OpenSSF guide for AI code assistants (8 to 11, 14 to 16) and CodeGuard (9, 10). Rule 13 comes from practice.
- **Another tool.** A tool that can start sub-agents and choose their model takes a column in the table at the top of `SKILL.md`, plus a file in `routing/`.

## Try your change

A skill is a set of instructions read by a model, so try it in a real session before you propose it, and say in the pull request which tool and which task you used.

From your clone, install it with `sh install.sh`, or start Claude Code with `claude --plugin-dir .`.

## Before a pull request

```sh
python3 scripts/check.py
python3 scripts/test_measure.py
sh scripts/test_install.sh
```

The first one verifies that the method and the tables still agree, and that each README names every line. If you changed how the agent behaves, also run the behaviour cases: the command is in [evals/README.md](evals/README.md).

## Documentation

`README.md` is in English and `README.fr.md` in French. Change both together.
