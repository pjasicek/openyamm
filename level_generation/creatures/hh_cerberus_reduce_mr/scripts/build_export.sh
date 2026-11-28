#!/usr/bin/env bash
# Reduced Cerberus export from the picked ladder candidate (work/ladder_<label>.blend, Cand_NN), the hound project's
# runtime order with only LOD0 replaced:
#   export_cand.py -> swap_lod0.py into the project export (materials, variants cerberus/three_jaws, emission, clips,
#   sockets, MawGlow byte for byte) -> transfer_normals_glb.py (the source's shading normals) -> tools/build_actor_lods.py
#   (LOD1 50 %, as lods_wrap.py) -> the hound's shrink_shadow_lods.py -> carry_variants.py -> lod_repair_claude repair.py
#   (LOD2/LOD3 ladder on the emission-free copy, run kept in lodrep/) -> verify_far_only.py -> emission.py as
#   build_runtime.sh -> the hound's strip_far_emission.py -> same_as_export.py -> winding check.
# Usage: scripts/build_export.sh i Cand_80   -> export/hh_cerberus.glb
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$here"
hound=../hh_hound_claude/scripts
repair=$repo/level_generation/creatures/lod_repair_claude
LV=$repair/venv/bin/python
BL="scripts/cap.sh /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
scripts/cand_glb.sh "$1" "$2"
n=${2#Cand_}
python3 scripts/transfer_normals_glb.py work/before/hh_cerberus_project_export.glb work/cand_$1_$n.glb work/pick_lod0.glb
$BL -P "$repo/tools/build_actor_lods.py" -- "$here/work/pick_lod0.glb" "$here/work/pick_lods.glb" --mesh-node Cerberus \
  2>&1 | grep -E "LOD triangles|Error" || true
MESH=Cerberus python3 $hound/shrink_shadow_lods.py work/pick_lods.glb work/pick_lods_shadowfix.glb
python3 scripts/carry_variants.py work/pick_lods_shadowfix.glb
python3 scripts/strip_emission.py work/pick_lods_shadowfix.glb work/pick_prelod.glb
run=$here/lodrep
LOD_REPAIR_RUN=$run LOD_REPAIR_PYTHON=$LV LOD_RENDER_CULL=1 scripts/cap.sh "$LV" "$repair/scripts/repair.py" \
  --world hesper --source "$here/work/pick_prelod.glb" hh_cerberus | tail -3
step=$("$LV" -c 'import json,sys; r=json.load(open(sys.argv[1])); assert r["accepted"], r; print(r["chosen"])' "$run/hh_cerberus/result.json")
"$LV" "$repair/scripts/verify_far_only.py" "$run/hh_cerberus/installed.glb" "$run/hh_cerberus/$step.glb" | tail -1
# emission exactly as hh_hound_claude/scripts/build_runtime.sh (cerberus EMIT colours, ember mask, maw glow)
python3 ../claude_shared/emission.py "$run/hh_cerberus/$step.glb" export/hh_cerberus.glb --material CerbHide \
  --mask ../hh_hound_claude/textures/hound_emission_mask.png --color cerberus=0.75,0.14,0.01 \
  --color three_jaws=1.0,0.55,0.12 --strength 1.0 --pulse 0.2,2.4 | tail -1
python3 ../claude_shared/emission.py export/hh_cerberus.glb export/hh_cerberus.glb --material MawGlow \
  --color 1.0,0.16,0.01 --strength 1.0 | tail -1
python3 $hound/strip_far_emission.py export/hh_cerberus.glb
python3 scripts/same_as_export.py work/before/hh_cerberus_project_export.glb export/hh_cerberus.glb
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/hh_cerberus.glb | tail -1
python3 scripts/glb_info.py export/hh_cerberus.glb | grep -E "NODE|openyamm"
ls -la export/hh_cerberus.glb
