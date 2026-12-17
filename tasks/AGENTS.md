# Notes for authoring task images

## The container has to stay alive

If the base image's `ENTRYPOINT`/`CMD` exits (`apache/airflow` runs `airflow`,
which prints help and returns), the task container stops as soon as it starts,
and every exec Harbor makes into it dies with **exit 137**. That looks like an
out-of-memory kill but is not one: raising `memory_mb` changes nothing, `dmesg`
is clean, and the same command run by hand in the same image succeeds. End such
a Dockerfile with:

```dockerfile
ENTRYPOINT []
CMD ["sleep", "infinity"]
```

## Everything starts FROM the shared base

`tasks/base/Dockerfile` carries Debian, node, the harnesses, uv and duckdb, about
2.5GB. It is tagged `hmdyb-task-base:1` in the local daemon and never pushed
anywhere: `just base` builds it (`just eval` and `just calibrate` depend on
that recipe), and the worker builds it at startup from its own copy of this
directory.

Docker shares a layer only when the whole parent chain matches, so a task
that brings its own base (`FROM apache/airflow`, say) shares nothing and stores
that 2.5GB again.

On the shared base, a task image reports 2.7-3GB but adds only 150-400MB on
disk. If a task needs something from another image, install it on the base
(`pip install apache-airflow`). That is usually cheaper than inheriting the image.

## Pre-installing the harnesses in a task image

Harbor installs the chosen harness into the task container on every rollout,
with no "already present, skip" path. A cold install is an nvm download, a Node
toolchain and an npm global install, on every trial.

With the same things baked into the image, the install step still runs, but as
a check instead of a download: `nvm install 22` finds 22 already there,
`npm i -g opencode-ai@latest` finds the latest already there. Minutes become
seconds, and a rollout no longer depends on npm being reachable.

Copy this block into a task's Dockerfile, below whatever the task itself needs.
It has to run as the user Harbor runs the agent as (`root` in these images),
because nvm installs into `$HOME`.

```dockerfile
# Pre-install the harnesses. Harbor installs them anyway; finding them present
# turns that into a version check rather than a download. Versions match
# harbor.agents.installed.node_install so nvm treats them as satisfied.
ENV NVM_DIR=/root/.nvm
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates git \
    && rm -rf /var/lib/apt/lists/* \
    && curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh | bash \
    && . "$NVM_DIR/nvm.sh" \
    && nvm install 22 \
    && npm i -g \
         opencode-ai@latest \
         @openai/codex \
         @earendil-works/pi-coding-agent \
    && npm cache clean --force
```

Keep the nvm version and Node major in step with Harbor. If Harbor bumps
`NVM_VERSION` or `DEFAULT_NODE_MAJOR`, a stale image downloads a second Node,
without a warning, which is slower than not pre-installing at all.

The pip-installed harnesses go through uv, which keeps them out of the task's own
Python environment:

```dockerfile
COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /uvx /usr/local/bin/
ENV UV_LINK_MODE=copy
ENV PATH="/root/.local/bin:$PATH"
RUN uv python install 3.12 \
    && uv cache prune --ci || true
```

swe-agent is not pre-installed: it runs `rm -rf /opt/sweagent-repo` and
re-clones every time, so a baked copy is deleted before it is used. The block
above still helps it: it checks for `uv` before fetching it, and
`uv python install 3.12` is the slow download.

`uv tool install` puts binaries in `/root/.local/bin`, hence the PATH line. A
**login** shell (`bash -lc`) re-sources `/etc/profile` and discards the image's
PATH, so `command -v duckdb` can fail there while it works for the harness.
That is not a missing install.
