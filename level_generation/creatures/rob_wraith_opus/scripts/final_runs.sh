#!/usr/bin/env bash
# final_runs.sh: candidate (cook, rows, private copy), every game run the boards need, holes; one after another, each waits for a free heavy slot
cd "$(dirname "$0")"; export LOCAL=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=$PWD/../work/tmp
bash cand.sh > ../work/tmp/cand.log 2>&1; tail -1 ../work/tmp/cand.log
r(){ bash ../../opus_wave/leadf_heavy.sh rob_wraith 6 timeout 170 python3 -B game.py "$@" 2>&1 | tail -1; }
r day1 --heads; r dungeon1 --heads; r fight1 --fight; r corpse1 --corpse
for i in 14113 14114 14115; do r corpse_$i --corpse --one --id=$i; done
for l in 1 2 3; do r day_l$l --level=$l; done; r old_day --old --heads; echo runs done
[ "${1:-}" = nogates ] && exit 0
python3 onelook.py
for t in b a c; do timeout 1500 bash ../../opus_wave/leadf_heavy.sh rob_wraith 6 /snap/bin/blender -b --factory-startup -P ../../opus_wave/see_through.py -- $PWD/../work/tmp/look_$t.glb LOD0 LOD1 LOD2 LOD3 > ../review/gates/holes_$t.txt 2>&1; grep -h "rays" ../review/gates/holes_$t.txt; done; echo all done
