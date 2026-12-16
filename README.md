# How Much Do You Bench? 🏋️

Every team gets the same small model, [Gemma 4 31B](https://huggingface.co/google/gemma-4-31b).
You make it a better data engineer by changing what is around it: its prompt,
its skills, its tools.

```mermaid
flowchart LR
    A["<b>Read a task</b><br/>instruction.md"] --> B["<b>Let the agent try</b><br/>just eval"]
    B --> C["<b>Look at the trace</b><br/>just view"]
    C --> D["<b>Change one thing</b><br/>agent.yaml"]
    D --> B
    C -- "happy with it" --> E["<b>Submit</b><br/>just submit"]
    E --> F(["🏆 Leaderboard"])
```

## Set up, once

1. [Fork this repo](https://github.com/datamindedacademy/how-much-do-you-bench/fork),
   one fork per team. Add your teammates under Settings > Collaborators.
2. On **your fork**: Code > Codespaces > `...` > **New with options**. Keep the
   4-core machine and paste your team key (from the kickoff message) in
   `GATEWAY_API_KEY`. The first start takes a while: it builds the task image.

Never commit the key. Your fork is public, and has to stay public to be graded.

## The loop

Start with this one. It takes about a minute and the starting agent fails it.

| | Do | You get |
|---|---|---|
| 1 | open [the task](tasks/survey-tooling-uptake/instruction.md) | what the agent is asked to do |
| 2 | `just eval` | PASS or FAIL, and which checks failed |
| 3 | `just view` in a second terminal | every step the agent took, in your browser |
| 4 | uncomment the system prompt in `agent.yaml`, change a line, `just eval` | a new run beside the old one |
| 5 | `git add -A && git commit -m "new prompt" && git push`, then `just submit` | a score on the [leaderboard](https://bench.playground.dataminded.cloud) |

**A trace.** This agent opened `docs/`, read one of the five files and started coding. That is why it failed.

![Trace: the agent lists docs/, reads codebook.md, then goes to the data](docs/images/trace.png)

**Your runs.** Newest first. Result 1.00 is a pass.

![Run list: two fails, then a pass](docs/images/runs.png)

Local runs are free to repeat. You have **ten submissions**.

## Pick the next task

Run any of these with `just eval <name>`.

| Task | What is broken |
|---|---|
| [`survey-tooling-uptake`](tasks/survey-tooling-uptake/instruction.md) | Python: count survey answers by the rules in the docs |
| [`incremental-dupes`](tasks/incremental-dupes/instruction.md) | dbt: the orders mart does not match the raw feed |
| [`duckdb-nulls`](tasks/duckdb-nulls/instruction.md) | SQL: two wrong numbers in a monthly report |
| [`log-rotation`](tasks/log-rotation/instruction.md) | Bash: a cleanup script that keeps and deletes the wrong files |
| [`voltpulse-alb`](tasks/voltpulse-alb/instruction.md) | Terraform: put a load balancer in front of an app |
| [`normalize-token-usage`](tasks/normalize-token-usage/instruction.md) | Python: three export formats into one |
| [`harbor-compare-runs`](tasks/harbor-compare-runs/instruction.md) | Python: compare two benchmark runs and chart them |

Work on one your agent fails. These are practice and do not count.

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
  claude-code and your own code (`agent/`) ready to uncomment. Notes per
  harness are in [docs/harnesses.md](docs/harnesses.md).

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
and put `GATEWAY_API_KEY=...` in a file called `.env`.

</details>
