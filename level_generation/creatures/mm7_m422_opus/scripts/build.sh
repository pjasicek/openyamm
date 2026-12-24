#!/usr/bin/env bash
# build.sh [project <set> ...|merge|compose|far|join]: paint -> maps -> LOD0 with tiers -> far maps -> export/mm7_m422.glb, from the named step on. Then candidate.sh and shoot.sh.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m422_opus; S=$P/scripts; C=$P/../claude_shared; V=$C/gltf_venv/bin/python; W=$P/../lod_repair_claude/venv/bin/python; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=6; k=${1:-merge}
[[ $k == project ]] && { shift; p=(); for s in "$@"; do $V $S/project.py $s > $L/proj_$s.log & p+=($!); done; for i in "${p[@]}"; do wait $i; done; k=merge; }
[[ $k == merge ]] && { $V $S/merge.py Head > $L/merge_Head.log & a=$!; $V $S/merge.py Body > $L/merge_Body.log; wait $a; k=compose; }
[[ $k == compose ]] && { $V $S/compose.py > $L/compose.log; k=far; }
$V $S/export.py > $L/export.log; python3 -B $C/region_variants.py $P/work/lod0_base.glb $P/work/lod0.glb $P/work/maps/ramps.json
[[ $k == far ]] && OPENBLAS_NUM_THREADS=1 $W $S/lods.py > $L/lods.log
$V $S/assemble.py
