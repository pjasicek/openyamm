#!/usr/bin/env bash
# final.sh [LOD1 triangles]: the reduced model from work/reduce/before/source_mm8_m428.glb (the installed export of 2026-12-23), all steps -> work/reduce/cand/${OUT:-final}/{mm8_m428,mm8_m428_dagger_opus}.glb. Installs nothing (install_reduced.sh does).
# j = budgets, bake and fit of LOD2 and LOD3; b = lighter budgets, only its LOD3 shadow is used; r7 = LOD1 (texture-aware collapse of LOD0, eyes and lids exact); then turned copies of the most open back faces of LOD3 (not LOD1: a dark notch in the skirt), light shadows, the dress kept under the hair (hairput.py), shadow doubles joined.
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; K=$W/cand; E=$K/${OUT:-final}; T=${1:-5300}; mkdir -p $E; export QEM=
on() { if [[ -d $HOME/oyamm-blender ]]; then "$@"; else $P/../opus_wave/on_server.sh "$@"; fi; }
bash $S/far.sh j; bash $S/far.sh b
on /snap/bin/blender -b --factory-startup --threads 2 -P $P/../mm6_arc1_opus/scripts/cover.py -- $K/j.glb find LOD3 | grep FIND; python3 -B $S/cover_far.py -- $K/j.glb $K/jc.glb LOD3:1370:3 | grep LOD3
bash $S/lod1.sh r7 $T $K/jc.glb final_
$PY $S/light_shadow.py $P $K/final_$T.glb $K/final_shadow.glb M428 0=$K/j.glb:2 1=$K/j.glb:2 2=$K/j.glb:3 3=$K/b.glb:3; $PY $S/hairput.py $K/final_shadow.glb $K/final_hair.glb; $PY $P/../opus_wave/merge_shadow_doubles.py $K/final_hair.glb $E/mm8_m428.glb
cp $P/../mm8_m424_opus/work/reduce/cand/final/mm8_m424_dagger_opus.glb $E/mm8_m428_dagger_opus.glb      # the same dagger as the dark elf man's, byte for byte, as before the reduction (mm8_m424_opus/scripts/reduce/red_dagger.py)
sha256sum $E/*.glb
