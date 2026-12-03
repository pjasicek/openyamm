#!/usr/bin/env bash
set -eu
project="$(cd "$(dirname "$0")/.." && pwd)"
game="$project/work/revision1/openyamm"
for arg in "$@"; do
    if [[ $arg == --headless-* ]]; then exec "$game" "$@"; fi
done
exec gdb --batch --nx --readnever -iex 'set debuginfod enabled off' -iex 'set auto-load off' \
    -ex 'set pagination off' -ex 'set disable-randomization off' -ex 'set print thread-events off' \
    -ex "source $project/../mm7_m398_rework_codex/scripts/game_pose_probe.py" -ex run --args "$game" "$@"
