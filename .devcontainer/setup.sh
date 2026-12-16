#!/usr/bin/env bash
# What the README asks for, beyond the devcontainer features. Runs once, when
# the codespace is created.
set -euo pipefail

sudo apt-get update -q && sudo apt-get install -yq jq
curl --proto '=https' --tlsv1.2 -sSf https://just.systems/install.sh \
  | sudo bash -s -- --to /usr/local/bin

curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
# The version the graders run.
uv tool install harbor==0.28.0

# The assistant to build with, set up in opencode.json. Not what gets scored:
# rollouts run in the task container, on Gemma, and read none of this.
curl -fsSL https://opencode.ai/v2/install | bash

cat >> ~/.bashrc <<'BASH'
export PATH="$HOME/.local/bin:$HOME/.opencode/bin:$PATH"
[ -n "${GATEWAY_API_KEY:-}" ] || echo "GATEWAY_API_KEY is not set. It is in the kickoff message; see 'Set up, once' in the README."
BASH

just --version && harbor --version && gh --version && docker --version
