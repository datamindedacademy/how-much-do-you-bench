set dotenv-load := true
gateway_url := env_var_or_default("GATEWAY_URL", "https://bench-llm.playground.dataminded.cloud/v1")
api_url := env_var_or_default("API_URL", "https://bench.playground.dataminded.cloud")

# The deployed gateway, so a fresh clone can run a task with nothing but a team
# key. Point GATEWAY_URL at http://host.docker.internal:4000/v1 to use a local
# `just gateway` instead.

# Run your working tree against a sample task. No commit needed.
#
# The harness comes from agent.yaml in the repo root, so switching to a
# different harness or attaching skills and MCP servers is an edit to that
# file rather than a change to this command.
#
# Run one task against your agent, no commit needed.
eval task="survey-tooling-uptake" agent_dir="agent": base
    #!/usr/bin/env bash
    set -euo pipefail
    P=$(just _task-path {{task}})
    KEY="${GATEWAY_API_KEY:-}"
    [ -n "$KEY" ] || { echo "set GATEWAY_API_KEY to your team key (see the kickoff message)"; exit 1; }
    # One request before the rollout, because the failure it catches is silent
    # and expensive: a key the gateway does not know 401s every turn, the
    # harness retries five times per turn, and the run ends at the agent
    # timeout with an empty trajectory that looks like a broken harness or a
    # confused model. Ten minutes to learn what this says in two seconds.
    #
    # A stale key is re-issued by whoever ran the kickoff; ask them.
    CODE=$(curl -s -o /dev/null -w '%{http_code}' "${GATEWAY_URL:-{{gateway_url}}}/models" \
      -H "authorization: Bearer $KEY") || true
    case "$CODE" in
      200) ;;
      401|403) echo "gateway rejected your key (HTTP $CODE); ask for a fresh one"; exit 1 ;;
      *) echo "the gateway does not answer (HTTP $CODE); tell the organisers"; exit 1 ;;
    esac
    # Grading builds tasks/ and adapter/ from the instructor's copy, never from
    # your commit, so an edit in either is silent divergence: it works here and
    # is absent when it counts. `if`, not `... | grep -q . && echo`, because
    # under `set -e` that list returns 1 in the normal case and kills the run.
    #
    # Catches uncommitted edits, which is how they start. An edit you committed
    # still diverges and this will not say so -- see the README.
    if [ -n "$(git status --porcelain tasks adapter 2>/dev/null)" ]; then
      echo "note: tasks/ or adapter/ differs from your commit -- grading uses the original"
    fi
    # A new name per run, so `just view` can show this run beside the last one.
    JOB="{{task}}-$(date +%m%d-%H%M%S)"
    # An Anthropic-speaking harness reads these; ours reads GATEWAY_*. Passing
    # both lets agent.yaml decide without this command knowing which.
    #
    # Claude Code appends /v1/messages itself, so it wants the host root. Handed
    # the OpenAI-style base it posts to /v1/v1/messages and reports the model as
    # missing, which reads like a bad model name rather than a bad URL.
    GW="${GATEWAY_URL:-{{gateway_url}}}"
    export ANTHROPIC_BASE_URL="${GW%/v1}"
    # Gemma on Bedrock refuses function tools whenever a reasoning request comes
    # with them, and an Anthropic-format `thinking` block becomes exactly that in
    # translation. Every agent here calls tools, so adaptive thinking is off.
    export CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING=1
    export OPENAI_BASE_URL="$GW"

    MOUNTS='[{"type":"bind","source":"{{justfile_directory()}}/{{agent_dir}}","target":"/submission-src","read_only":true}'

    # harbor is a uv tool, so the repo is not on its sys.path.
    PYTHONPATH={{justfile_directory()}} harbor run \
      --config agent.yaml -p "$P" -n 1 -o jobs --job-name "$JOB" -y \
      --mounts "$MOUNTS]" \
      --ae SUBMISSION_LOCAL_DIR=/submission-src \
      --ae GATEWAY_URL="$GW" \
      --ae GATEWAY_API_KEY="$KEY" --ae ANTHROPIC_API_KEY="$KEY" \
      --ae OPENAI_API_KEY="$KEY" || STATUS=$?
    # These do sit in argv, where any local process can read them while the
    # rollout runs. Left as they are: --ae is the only way to put a variable in
    # the agent's container (--env-file loads harbor's own environment, not the
    # container's), this is a laptop rather than a shared host, and the same key
    # is already in .env beside it.
    just _summary {{task}} "$JOB"
    exit "${STATUS:-0}"

# Pass or fail, the failed checks, the next command. One line per agent.
[private]
_summary task job:
    #!/usr/bin/env bash
    set -euo pipefail
    shopt -s nullglob
    TRIALS=(jobs/{{job}}/*/)
    [ ${#TRIALS[@]} -gt 0 ] || { echo "the run did not start; the reason is above"; exit 1; }
    NEXT="edit agent.yaml, then just eval {{task}}"
    for T in "${TRIALS[@]}"; do
      echo
      case "$(cat "${T}verifier/reward.txt" 2>/dev/null || true)" in
        1) printf '\033[1;32mPASS\033[0m  {{task}}\n'; NEXT="just eval <another task>, or just submit" ;;
        "") printf '\033[1;33mNO RESULT\033[0m  {{task}}: the checks did not run\n' ;;
        *) printf '\033[1;31mFAIL\033[0m  {{task}}\n'
           grep -E '^(FAIL|FAILED|ERROR) ' "${T}verifier/test-stdout.txt" | cut -c1-160 | head -5 | sed 's/^/   /' || true ;;
      esac
      # Harbor writes this when something broke or ran out of time.
      [ ! -f "${T}exception.txt" ] || echo "   $(tail -n 1 "${T}exception.txt" | cut -c1-200)"
    done
    echo
    echo "   trace:  just view, then http://127.0.0.1:8080/jobs/{{job}}/trials/$(basename "$T")"
    echo "   checks: ${T}verifier/test-stdout.txt"
    echo "   next:   $NEXT"


# Refuses uncommitted or unpushed work and sends the full commit hash, because
# each of those fails twenty minutes later rather than immediately.
#
# The team argument is optional and only there for readability: your key says
# which team you are, and a name that disagrees with it is refused rather than
# believed.
#
# Submit your agent for grading.
submit team="":
    #!/usr/bin/env bash
    set -euo pipefail
    # Untracked files count: a skill you forgot to add is not in the commit.
    [ -z "$(git status --porcelain)" ] || { git status --short
      echo "commit these first: git add -A && git commit -m 'what changed' && git push"; exit 1; }
    git fetch -q origin
    # Is this commit on the remote, rather than is it on the remote copy of a
    # branch with the same name. A detached HEAD -- which is how jj leaves a
    # colocated repository -- has no branch name to compare, and reported an
    # up-to-date commit as unpushed.
    git branch -r --contains HEAD 2>/dev/null | grep -q . \
      || { echo "this commit is not on the remote; run: git push"; exit 1; }
    SHA=$(git rev-parse HEAD)
    URL=$(git remote get-url origin | sed -e 's#^git@github.com:#https://github.com/#' -e 's#\.git$##')
    KEY="${GATEWAY_API_KEY:-}"
    [ -n "$KEY" ] || { echo "set GATEWAY_API_KEY to your team key (see the kickoff message)"; exit 1; }
    echo "submitting $SHA to $URL"
    # The same key that reaches the model. It is what says which team this is:
    # the name below is a label, and a wrong one is refused rather than believed.
    #
    # Handed to curl through a config file on a file descriptor rather than as
    # an argument: everything in argv is readable by any process on the machine
    # for as long as the command runs.
    # `if`, not `[ -n ... ] && ...`: under `set -e` that list returns 1 when the
    # team is empty, which is the normal case, and the recipe exits before it
    # submits anything.
    BODY="{\"repo_url\":\"$URL\",\"commit\":\"$SHA\"}"
    if [ -n "{{team}}" ]; then
      BODY="{\"team\":\"{{team}}\",${BODY#\{}"
    fi
    curl -sS --fail-with-body -X POST {{api_url}}/submit -H 'content-type: application/json' \
      --config <(printf 'header = "Authorization: Bearer %s"\n' "$KEY") \
      -d "$BODY" || { echo; echo "not submitted; the reason is above"; exit 1; }
    echo
    echo "submitted. Watch it run: {{api_url}}"

# Stop a submission you no longer want scored. Rollouts already running finish;
# everything still queued is dropped, and the board says cancelled rather than
# leaving it looking stalled.
#
# It does not give the submission back -- the limit is on submitting, not on
# finishing.
#
# Cancel a running submission.
cancel submission_id:
    #!/usr/bin/env bash
    set -euo pipefail
    KEY="${GATEWAY_API_KEY:-}"
    [ -n "$KEY" ] || { echo "set GATEWAY_API_KEY to your team key (see the kickoff message)"; exit 1; }
    curl -sS --fail-with-body -X POST {{api_url}}/cancel -H 'content-type: application/json' \
      --config <(printf 'header = "Authorization: Bearer %s"\n' "$KEY") \
      -d "{\"submission_id\":\"{{submission_id}}\"}"
    echo

show-config agent_dir="agent":
    PYTHONPATH={{justfile_directory()}} harbor run --config agent.yaml -p tasks/incremental-dupes --print-config

#
# Confirm a task is solvable and that its verifier actually fails when unsolved.
calibrate task="incremental-dupes": base
    #!/usr/bin/env bash
    set -euo pipefail
    P=$(just _task-path {{task}})
    rm -rf jobs/oracle jobs/nop
    harbor run -p "$P" -a oracle -n 1 -o jobs --job-name oracle -y
    harbor run -p "$P" -a nop -n 1 -o jobs --job-name nop -y
    echo "oracle must score 1.0 and nop must score 0.0"

# Print the directory a task id lives in. Not for direct use; `eval` and
# `calibrate` share it.
#
# Also looks in tasks-scored/, which only exists for whoever runs the event: the
# instructor repo clones this one, so the same command works from either side
# without a second spelling.
[private]
_task-path task:
    #!/usr/bin/env bash
    set -euo pipefail
    for d in tasks/{{task}} tasks-scored/{{task}} ../tasks/{{task}}; do
      [ -f "$d/task.toml" ] && { echo "$d"; exit 0; }
    done
    echo "no task '{{task}}'. Pick one of:" >&2
    for t in tasks/*/task.toml; do basename "$(dirname "$t")"; done >&2
    exit 1

# Trajectories, results and timings for every run in jobs/. No infrastructure:
# it reads the directory Harbor already wrote.
#
# See what your agent actually did. Start here after every eval.
view:
    @[ -d jobs ] || { echo "no runs yet; start one with: just eval"; exit 1; }
    harbor view jobs

# Every task image starts FROM this one, so it carries the coding harnesses and
# gets built once instead of per task. Docker skips the work when the layers are
# already there, so calling this before every run costs nothing after the first.
#
# Build the shared base image for the task containers.
base:
    @docker image inspect hmdyb-task-base:1 >/dev/null 2>&1 || echo "Building the task image. First time only, takes several minutes."
    docker build -q -t hmdyb-task-base:1 tasks/base

