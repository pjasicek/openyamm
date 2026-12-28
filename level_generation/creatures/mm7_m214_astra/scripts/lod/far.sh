#!/bin/bash
# far.sh [1 2 3 s0 s1 s2 s3]: far models, shadow models, their UVs and maps from work/frozen and work/maps, then the whole GLB in work/cand; then the see-through test of the bare levels and the lining of what a ray still met from behind.
# Default all; caps as for reduce.py (3=840). Through lane_e.sh local 8. Shadows do not depend on the changes for the far levels.
set -eu; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; C=$P/..; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; export OMP_NUM_THREADS=3 TMPDIR=$P/work/tmp; G=$P/work/cand/mm7_m214.glb
A=("$@"); [ ${#A[@]} -gt 0 ] || A=(1 2 3 s0 s1 s2 s3); for a in "${A[@]}"; do $PY $P/scripts/lod/reduce.py $a | sed "s/np.str_(\('[A-Za-z.]*'\))/\1/g" & done; wait
L=$(printf '%s\n' "${A[@]}" | grep -v s | cut -c1 || true)
if [ -n "$L" ]; then $C/claude_shared/xatlas_venv/bin/python $P/scripts/lod/unwrap.py $L; for i in $L; do $PY $P/scripts/lod/maps.py $i & done; wait; fi
$PY $P/scripts/clay.py $G final | tail -14
if [ -n "$L" ]; then bash $P/scripts/lod/see.sh $G $(printf 'LOD%s ' $L); B=(0 4000 1600 900); $PY $P/scripts/lod/line.py $(for i in $L; do echo $i=${B[$i]}; done); $PY $P/scripts/clay.py $G final | tail -1; bash $P/scripts/lod/see.sh $G $(printf 'LOD%s ' $L); fi
