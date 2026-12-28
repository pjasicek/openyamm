#!/usr/bin/env bash
# all_clips.sh [clip ...]: clips (default all) side by side, merged, clay GLB, all gates.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; set -- ${@:-Standing Attack Walk2 Running Sprint Death Hit Fidget}
"$P/scripts/run_clips.sh" "$@" | grep -i "error\|Trace\|short\|hang" | cut -c1-330; "$P/scripts/run.sh" merge_clips.py && "$P/scripts/run.sh" clay_glb.py && "$P/scripts/gates.sh"
cat $P/work/gates/own_*.txt | grep -v "^\['" | grep "==\|FAIL\|lowest\|fastest"; cat $P/work/gates/{scan,gait1}.txt | cut -c1-220
