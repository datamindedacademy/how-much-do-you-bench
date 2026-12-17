# Your own agent

For when you write your own harness. To use it, uncomment the `custom` block
in `../agent.yaml` and move it to the top. Only the first agent there is graded.

## How it is started

```
uv run agent --instruction "<the task instruction>"
```

Keep `agent = "agent.main:main"` under `[project.scripts]` in `pyproject.toml`.
Everything else is yours. Add dependencies to `pyproject.toml` and commit
`uv.lock`. It is installed with `uv sync --frozen`.

## What it gets

| Variable | |
|---|---|
| `GATEWAY_URL`, `GATEWAY_API_KEY` | The only way to the model. OpenAI Chat Completions and Responses APIs. |
| `SKILLS_DIR` | The skills listed under `skills:` in `agent.yaml`. |
| `MCP_CONFIG` | A `.mcp.json` made from `mcp_servers:` in `agent.yaml`. |

The starting code ignores `SKILLS_DIR` and `MCP_CONFIG`. Reading them is up to you.

## The model

Gemma 4 31B, called `gemma`. 262,144 tokens of context.

- **One tool call per turn**, even when you ask for more. Plan your loop
  around that.
- **No reasoning unless you ask.** Send `reasoning_effort` (for example
  `"high"`). On Chat Completions it comes back in `reasoning_content`, on
  `/responses` as a reasoning item.
- **Tool call ids are unique per call.**
