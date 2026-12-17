#!/usr/bin/env bash
# Run a project python script with the gltf venv from the project folder. Usage: scripts/tex.sh <script.py> [args...]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$here"
/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python "scripts/$1" "${@:2}" 2>&1 | grep --line-buffered -v "Unexpected value\|RuntimeWarning"
