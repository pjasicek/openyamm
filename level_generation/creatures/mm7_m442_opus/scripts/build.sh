#!/usr/bin/env bash
# build.sh [nomaps]: maps -> far maps -> GLBs -> nine looks: export/mm7_m442.glb and export/mm7_m442_sickle.glb, work/whole.glb (with the sickle, for gates outside the game)
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m442_opus; C=$P/../claude_shared; PY=$C/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=4 TMPDIR=$P/work/tmp; mkdir -p $P/export
[[ ${1:-} == nomaps ]] || python3 -B $P/scripts/compose.py > $P/work/logs/compose.log
python3 -B $P/scripts/far_maps.py > $P/work/logs/far_maps.log; python3 -B $P/scripts/far_ramps.py
$PY -B -W ignore $P/scripts/export.py | tail -2; $PY -B -W ignore $P/scripts/export.py withsickle | tail -1; $PY -B -W ignore $P/scripts/export_sickle.py
python3 -B $C/region_variants.py $P/work/model_base.glb $P/export/mm7_m442.glb $P/work/maps/ramps_all.json | tail -1; python3 -B $C/region_variants.py $P/work/whole_base.glb $P/work/whole.glb $P/work/maps/ramps.json | tail -1; cp $P/work/sickle_base.glb $P/export/mm7_m442_sickle.glb
python3 -B $C/tier_textures.py $P/work/maps/m442_basecolor.png $P/work/maps/m442_region_mask.png $P/work/maps/ramps.json $P/work/maps/tier 0 > /dev/null
for l in 2 3; do python3 -B $C/tier_textures.py $P/work/maps/m442_lod${l}_basecolor.png $P/work/maps/m442_lod${l}_region_mask.png $P/work/maps/ramps.json $P/work/maps/tierlod$l 0 > /dev/null; done; ls -la $P/export
