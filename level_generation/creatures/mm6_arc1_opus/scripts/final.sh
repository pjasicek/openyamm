#!/usr/bin/env bash
# final.sh: whole build, and only if it is good the clips, gates and review pictures (stop_a.sh)
D=$(dirname "$(realpath "$0")"); L=$D/../work/logs
bash "$D/build.sh" || exit 1
bash "$D/stop_a.sh"; grep -h "rror\|: max\|floor\|SEE A\|SEE    \|-> [1-9]\|short" "$L/stop_a.txt" | cut -c1-330
