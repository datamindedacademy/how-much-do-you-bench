# Harnesses

Five harnesses can be graded. `just submit` refuses any other.

| Harness | In `agent.yaml` |
|---|---|
| opencode 2 (the default) | `name: opencode-v2`, `model_name: gateway/gemma`, with the provider block that is already there |
| pi | `name: pi`, `model_name: openai/gemma`, `kwargs: {model_api: openai-completions}` |
| claude-code | `name: claude-code`, `model_name: gemma` |
| trae-agent | `name: trae-agent`, `model_name: openai/gemma` |
| your own code | `name: custom`, `import_path: adapter.submission_agent:Submission`, `model_name: gemma` |

Only the first entry in `agent.yaml` is graded.

## Measured on 2026-12-17

Each harness ran once on two practice tasks, through the event's gateway.

| Harness | `duckdb-nulls` | `rerun-export` | Input tokens on `duckdb-nulls` |
|---|---|---|---|
| opencode 2 | pass | fail | 68k |
| pi (`thinking: high`) | pass | fail | 35k |
| claude-code | pass | fail | 140k |
| trae-agent | pass | fail | 111k |
| your own code | pass | fail | not counted by Harbor |

No harness is better out of the box. What you give it is what makes the difference.

## Notes per harness

**opencode 2.** Keep `disable_web_search: true`. Without it the agent may try a
web search, which waits for a person to approve it, and the run then ends as a
failure even when the task is solved. The provider block in `agent.yaml` makes
the model's reasoning visible in the trace.

**pi.** It does not start without `model_api: openai-completions`. Thinking is
off unless you add `thinking: high` to `kwargs`.

**claude-code.** It speaks the Anthropic API. The gateway drops its thinking on
requests with tools, so it runs without reasoning. It used the most tokens of
the five.

**trae-agent.** Nothing extra needed.

**Your own code.** See [agent/README.md](../agent/README.md). It runs in `/app`,
the task's folder.

## The model through the gateway

- One tool call per turn, even when you ask for more.
- Reasoning only when the harness asks for it (`reasoning_effort`).
- 262,144 tokens of context.
- Tool schemas with `propertyNames`, `not` or `if`/`then` are refused by the
  model's provider. The gateway removes those keywords, so the request goes through.
