# Your own agent

Only needed if you write your own harness instead of using opencode. To use
it, uncomment the `custom` block in `../agent.yaml` and move it to the top:
only the first agent there is graded.

## How it is started

```
uv run agent --instruction "<the task instruction>"
```

Keep `agent = "agent.main:main"` under `[project.scripts]` in `pyproject.toml`.
Everything else is yours. Add dependencies to `pyproject.toml` and commit
`uv.lock`: it is installed with `uv sync --frozen`.

## What it gets

| Variable | |
|---|---|
| `GATEWAY_URL`, `GATEWAY_API_KEY` | The only way to the model. OpenAI Chat Completions and Responses APIs. |
| `SKILLS_DIR` | The skills listed under `skills:` in `agent.yaml`. |
| `MCP_CONFIG` | A `.mcp.json` made from `mcp_servers:` in `agent.yaml`. |

The starting code ignores `SKILLS_DIR` and `MCP_CONFIG`. Reading them is up to you.

## The model

Gemma 4 31B, called `gemma`. Measured in August 2026, through the old gateway:

- **One tool call per turn.** Pass `parallel_tool_calls=False`.
- **Reasoning is hidden on Chat Completions**, but you still pay for it. Use
  `/responses` to see it.
- **256K context.** Every token counts on a tie, so do not keep appending.
- **3.5 MB per request**, images included.
