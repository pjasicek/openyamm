#!/usr/bin/env bash
# sculpt.sh <script.py> [args]: one sculpting step in the environment with the mesh library.
D="$(cd "$(dirname "$0")" && pwd)"; export OPENBLAS_NUM_THREADS=2; exec "$D/../../claude_shared/meshlab_venv/bin/python" "$D/$1" "${@:2}"
