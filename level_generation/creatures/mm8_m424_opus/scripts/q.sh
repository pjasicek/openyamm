#!/usr/bin/env bash
# q.sh "script.py args" ...: a batch of Blender scripts, one after another, through one runner that keeps its heavy slot while batches come in
# (it leaves after 40 s without work). Prints each script's last lines; stops at the first error. A job starting with "sh:" is a shell command.
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/work/tmp; D=$(dirname "$(realpath "$0")"); Q=$D/../work/queue; b=$Q/$(date +%s%N); printf "%s\n" "$@" > "$b.tmp"; mv "$b.tmp" "$b.job"
( exec 9>"$Q/runner.lock"; flock -n 9 && setsid bash "$D/../../opus_wave/heavy3.sh" ${GB:-8} bash "$D/runner.sh" >> "$Q/runner.log" 2>&1 & )
while [[ ! -e $b.done ]]; do sleep 1; done; cat "$b.done"
