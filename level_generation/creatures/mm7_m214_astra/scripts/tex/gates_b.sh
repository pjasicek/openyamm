#!/bin/bash
# gates_b.sh: STOP B gates on the painted GLB; lane_e.sh server 8. Results in review/claude/stop_b/gates/
set -u; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; PY="$P/../claude_shared/gltf_venv/bin/python"; G=$P/work/cand/mm7_m214.glb; O=$P/review/claude/${BOARDS:-stop_b}/gates; export TMPDIR=$P/work/tmp OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1; mkdir -p $O
b() { /snap/bin/blender --background --factory-startup --threads 2 --python "$@" 2>&1 | grep -v "^Blender\|^$"; }
sha256sum $G > $O/tested.txt
$PY $P/scripts/check_glb.py $G > $O/check_glb.txt 2>&1 &
$PY $P/scripts/gait_gate.py $G > $O/gait_gate.txt 2>&1 &
$PY $P/scripts/scan.py $G > $O/scan.txt 2>&1 &
$PY $P/scripts/texture_quality.py $G --by-bone > $O/texture_quality.txt 2>&1 &
wait
i=0; for c in "Standing Walking Running" "Attack" "Hit Fidget" "Death Dead"; do i=$((i+1)); b $P/scripts/cr/holes.py -- $G $P/work/tmp/h_$i.csv $c > $O/holes_$i.txt & done; wait
for s in poke gap string_cut grip outline_fit; do $PY $P/scripts/cr/$s.py > $O/$s.txt 2>&1 & done; wait
for c in "Standing Walking" "Running Hit" "Attack" "Fidget" "Death Dead"; do set -- $c; b $P/scripts/cr/touch.py -- "$@" > $O/touch_$1.txt & done; wait
b $P/scripts/look_check.py -- $G $O/look.png --turns=-30,-15\;-30,15\;30,-15\;30,15 --size 340 --cols 4 > $O/look.txt
