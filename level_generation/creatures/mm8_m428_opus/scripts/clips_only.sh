#!/usr/bin/env bash
# clips_only.sh : new clips into work/lod0.glb without touching paint or maps (30 s)
set -euo pipefail; D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; S=$D/scripts; C=$D/../claude_shared; export TMPDIR=$D/work/tmp
$C/gltf_venv/bin/python -W ignore $S/export.py $D/work/lod0_base.glb $D/work/maps | tail -1; python3 -B $C/region_variants.py $D/work/lod0_base.glb $D/work/lod0.glb $D/work/maps/ramps.json | tail -1
