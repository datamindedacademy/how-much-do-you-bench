#!/bin/bash
# CI writes build.env and then runs this script.
set -euo pipefail
image build /app -o /out/image
