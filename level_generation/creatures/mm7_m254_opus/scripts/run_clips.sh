#!/usr/bin/env bash
# run_clips.sh name ...: each clip in its own process, into work/tmp/c_<name>.npz; log in work/logs. merge_clips.py puts them together.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus
for k in "$@"; do ( "$P/scripts/run.sh" clips.py "$k" out="$P/work/tmp/c_$k.npz" > "$P/work/logs/c_$k.log" 2>&1 ) & done; wait
for k in "$@"; do echo "== $k"; grep -v "^Standing" "$P/work/logs/c_$k.log" | tail -12; done
