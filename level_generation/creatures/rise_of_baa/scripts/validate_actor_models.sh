#!/usr/bin/env bash
# Lane L8: the engine's actor-model validation over every world after an install (MODEL_BATCH_ORCHESTRATION.md §5).
# usage: validate_actor_models.sh <log file>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
cd "$repo" || exit 2
timeout 900 ./build/game/openyamm --headless-validate-actor-models --all-worlds > "$1" 2>&1
echo "exit $?"
