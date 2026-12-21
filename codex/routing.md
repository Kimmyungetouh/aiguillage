# Routing of the Codex models

| Step | Model | Effort |
|---|---|---|
| Plan | gpt-6.2-astra | high |
| Delicate writing | gpt-6.2-astra | high |
| Ordinary writing | gpt-6.2-sol | high |
| Mechanical writing | gpt-6.1-terra | low |
| Interface design | gpt-6.2-astra | high |
| Interface wiring | gpt-6.2-sol | high |
| Visual check | gpt-6.1-terra | high |
| Writing tests | gpt-6.2-sol | medium |
| Running tests | gpt-6.1-terra | low |
| Code search | gpt-6.1-terra | low |
| Review | gpt-6.2-astra | high |
| Diagnosis | gpt-6.2-astra | high |

## Limits

| Setting | Value |
|---|---|
| Parallel agents | 3 |
| Tries before moving up | 2 |
| Journal | on |

For a failing piece, move up from `gpt-6.1-terra` to `gpt-6.2-sol`, then to `gpt-6.2-astra`, keeping the effort if it is available. At the last model, or for a custom model outside this list, move up one notch among the efforts it accepts, in the order `low`, `medium`, `high`, `xhigh`, `max`, `ultra`. Use only the combinations offered by the session.
