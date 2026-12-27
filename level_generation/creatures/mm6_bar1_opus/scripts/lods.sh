#!/usr/bin/env bash
# lods.sh [levels]: LOD1 to LOD3 and the shadow meshes from work/lod0.glb
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; export TMPDIR=$P/work/tmp
SUPERSAMPLE=2 bash $P/../opus_wave/heavy3.sh 8 $P/../claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/lods.py ${@:-LOD1 LOD2 LOD3 S0 S1 S2 S3} > $P/work/logs/lods.log 2>&1; echo "LODSDONE $?" >> $P/work/logs/lods.log
