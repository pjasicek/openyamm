#!/usr/bin/env bash
# gear_steps.sh: ladders of reduced pieces for crossbow, bolt and quiver (shared weapon_steps.py) -> work/reduce/steps_<name>.npz
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; W=$P/work/reduce; S=$P/../mm7_m170_opus/scripts/reduce; export TMPDIR=$P/work/tmp
for n in crossbow bolt quiver; do $P/../opus_wave/heavy3.sh 4 /snap/bin/blender -b --factory-startup --threads 2 --python-exit-code 1 -P $S/weapon_steps.py -- $W/before/source/mm8_m416_$n.glb $W/steps_$n.npz 2>&1 | grep -v "^Info\|^Blender\|^$" | tail -3 | cut -c1-300; done
