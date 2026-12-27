#!/usr/bin/env bash
# final.sh: proof that the plain build gives the approved files (10,800 / 3,399 / 1,443 / 873, shadows 1,193 / 992 / 593 / 343, staff 962 / 338 / 191 / 155): builds beside export/ and compares the sums. Run it through opus_wave/heavy3.sh 10.
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m460_opus; K=$P/work/reduce/cand/final
bash $P/scripts/reduce/build.sh final
$P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/reduce/staff_far.py $P/work/before_reduce/mm8_m460_staff_opus.glb $K/mm8_m460_staff_opus.glb
for m in mm8_m460 mm8_m460_staff_opus; do cmp $K/$m.glb $P/export/$m.glb && echo "$m same as export"; done
