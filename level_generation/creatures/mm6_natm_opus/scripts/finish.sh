#!/usr/bin/env bash
# finish.sh [LOD2 LOD3 ...: collapse these again]: lighter levels and shadow meshes as in scripts/reduce/final.json from work/lod_src.glb (after paint.sh), then final.sh and the cooked candidate in work/cand. Nothing outside this project, nothing into ready/ or export/.
set -euo pipefail; N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; C=$N/..
bash $C/opus_wave/heavy3.sh 16 $C/claude_shared/gltf_venv/bin/python -W ignore -B $N/scripts/lods.py "$@" > $N/work/logs/lods.out 2>&1; tail -1 $N/work/logs/lods.out; bash $N/scripts/final.sh; bash $N/scripts/candidate.sh | tail -6
