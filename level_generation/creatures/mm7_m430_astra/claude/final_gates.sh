#!/usr/bin/env bash
# final_gates.sh: gates on ready/*.glb itself -> review/claude/stopE/gates/. Contacts, floor, openings and film gates read the grey parts; same_shape.py proves that the painted file has the same triangles, weights and clips.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra;D=$P/work/claude/probes;B=$P/review/claude/stopE/gates;G=$P/ready/mm7_m430.glb;K=$P/ready/mm7_m430_dagger_astra.glb;mkdir -p $B;export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=4 PYTHONPATH=/home/pjasicek/github/OpenYAMM/tools
python3 $D/check_glb.py $G $K > $B/check.txt 2>&1;python3 $D/check_winding.py $G $K > $B/winding.txt 2>&1;python3 $D/gait_gate.py $G > $B/sway.txt 2>&1
for q in cloth_motion robe_wobble; do python3 $D/$q.py $G Standing Walking Jog Sprint Running Fidget Attack Hit Death Dead > $B/$q.txt 2>&1; done
python3 $P/claude/same_shape.py > $B/same_shape.txt 2>&1;python3 $P/claude/same_clips.py $G > $B/clips.txt 2>&1;python3 $P/claude/floor.py > $B/floor.txt 2>&1
