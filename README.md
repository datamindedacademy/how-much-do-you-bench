# How Much Do You Bench? 🏋️

Every team gets the same small model, [Gemma 4 31B](https://huggingface.co/google/gemma-4-31b).
You make it a better data engineer by changing what is around it: its prompt,
its skills, its tools.

[![The loop in five steps: read the task, run it, look at what the agent did, change agent.yaml, run again](docs/images/loop.gif)](docs/start.mp4)

▶️ **[Watch how it works](docs/start.mp4)** (2 minutes)

## Set up, once

1. [Fork this repo](https://github.com/datamindedacademy/how-much-do-you-bench/fork),
   one fork per team. Add your teammates under Settings > Collaborators.
2. On **your fork**: Code > Codespaces > `...` > **New with options**. Keep the
   4-core machine. Paste your team key (from the kickoff message) in
   `GATEWAY_API_KEY`, and the name you want on the leaderboard in `TEAM_NAME`.
   The first start takes about 8 minutes.

Never commit the key. Your fork is public, and has to stay public to be graded.

## The loop

| | Do | You get |
|---|---|---|
| 1. Read | open [the first task](tasks/migrate-in-place/instruction.md) | what the agent is asked to do |
| 2. Run | `just eval migrate-in-place` | PASS or FAIL, and which checks failed |
| 3. Look | `just view` in a second terminal | every step the agent took, in your browser |
| 4. Change | uncomment the system prompt in `agent.yaml` and say how to work | a better agent, you hope |
| 5. Run again | `just eval migrate-in-place` | a new run beside the old one |

The same agent can pass once and fail the next time, so run a task a few times.
Local runs are free.

**Happy with it?** Commit, push, and run `just submit`. Your score shows up on the
[leaderboard](https://bench.playground.dataminded.cloud). You have **ten submissions**.

## Practice tasks

| Task | With | What is going on |
|---|---|---|
| [`migrate-in-place`](tasks/migrate-in-place/instruction.md) | Python, DuckDB | The members table needs a new shape |
| [`incremental-dupes`](tasks/incremental-dupes/instruction.md) | dbt | The orders do not match the raw feed |
| [`dbt-data-tests`](tasks/dbt-data-tests/instruction.md) | dbt | A customer was in twice, and the build stayed green |
| [`duckdb-nulls`](tasks/duckdb-nulls/instruction.md) | SQL | Two numbers in the monthly report are wrong |
| [`price-as-of`](tasks/price-as-of/instruction.md) | SQL | Last year's revenue keeps moving |
| [`visits-by-hour`](tasks/visits-by-hour/instruction.md) | Python | The shops seem to be busy before they open |
| [`rerun-export`](tasks/rerun-export/instruction.md) | Python, DuckDB | The accountant got two wrong files |
| [`partition-pruning`](tasks/partition-pruning/instruction.md) | Python | The daily report takes longer every week |
| [`normalize-token-usage`](tasks/normalize-token-usage/instruction.md) | Python | Three exports, three formats |
| [`log-rotation`](tasks/log-rotation/instruction.md) | Bash | The cleanup script ate part of the archive |
| [`voltpulse-alb`](tasks/voltpulse-alb/instruction.md) | Terraform | Nobody can reach the app |
| [`k8s-move-namespace`](tasks/k8s-move-namespace/instruction.md) | Kubernetes | An experiment went to production and has to move |
| [`docker-key-in-image`](tasks/docker-key-in-image/instruction.md) | Docker | Our secret key is in a published image |

Work on one your agent fails. Then ask: what would a good engineer have done
here, and where else does that apply? Practice tasks do not count for your score.

## What happens when you submit

Your commit runs on a set of **private tasks**: the same kind of work, but
harder. Your row on the leaderboard counts up while they run. Click it to see
pass or fail for each task. You do not see the private tasks or their traces,
so fix habits, not single tasks.

Most tasks passed wins. On a tie, fewer tokens wins.

## More, when you need it

<details>
<summary><b>Ideas to try</b></summary>

- **Write a skill.** Make `skills/my-skill/SKILL.md` and list the folder under
  `skills:` in `agent.yaml`. The agent reads it when a task matches the description.

  ```markdown
  ---
  name: my-skill
  description: When to use this, in one sentence.
  ---
  What to do, step by step.
  ```

- **Borrow a skill**, like the one from [polars](https://github.com/polars-inc/skills).
  Copy the folder into `skills/`. A link to another repo can silently find nothing.
- **Give it documentation.** The context7 block in `agent.yaml` lets the agent
  look up current library docs.
- **Say less.** The model makes one tool call per turn, and instructions it
  ignores still cost tokens.
- **Try another harness.** opencode is the default. `agent.yaml` has pi,
  claude-code and your own code (`agent/`) ready to uncomment. Only
  `opencode-v2`, `pi`, `claude-code`, `trae-agent` and `custom` (your own
  code) can be graded. `just submit` refuses any other. Notes per harness are
  in [docs/harnesses.md](docs/harnesses.md).

</details>

<details>
<summary><b>Something does not work</b></summary>

- **`GATEWAY_API_KEY` is not set**: add it at
  [github.com/settings/codespaces](https://github.com/settings/codespaces), give
  your fork access, and reload the codespace.
- **`gateway rejected your key`**, or `User not found` in opencode: the key is wrong.
- **The viewer did not open**: open the Ports tab and click the globe next to 8080.
- **You submitted by mistake**: `just cancel <id>` stops it. You do not get it back.
- **Codespace hours**: a personal account has 30 free hours a month on this
  machine. Stop it when you are done.

</details>

<details>
<summary><b>What counts and what does not</b></summary>

- Graded: the first agent in `agent.yaml`, plus `skills/` and `agent/` from your
  commit. `just submit` refuses a config that cannot be graded, and that does
  not cost you a submission.
- Not graded: edits to `tasks/` and `adapter/`. Grading uses our copy.
- `opencode.json` is for you: run `opencode` in the terminal to get a coding
  assistant (Claude, paid from your team key, $50 per team). Your benchmark
  agent never sees it.

</details>

<details>
<summary><b>Work on your own machine</b></summary>

Install [Docker](https://docs.docker.com/get-started/), [uv](https://docs.astral.sh/uv/)
and [just](https://github.com/casey/just), run `uv tool install harbor==0.28.0`,
and put `GATEWAY_API_KEY=...` and `TEAM_NAME=...` in a file called `.env`.

</details>
