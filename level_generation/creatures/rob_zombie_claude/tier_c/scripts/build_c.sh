#!/usr/bin/env bash
# Tier C runtime LOD0 chain (0 credits) from the locked work files:
#   rig_c (mirrored right fingers, Sword_R, mirrored Attack, wrist turn) -> splice -> grip_c (finger curl on the haft)
#   -> rig_c with the curl -> splice -> arm_clear_c (upper arm abduction) -> prop_clear_c (wrist lift)
#   -> work/<tag>_lod0.glb; the pickaxe props/pickaxe_<tag>.glb with the roll and tilt rig_c reports.
# Usage: build_c.sh <tag>      Env: WRIST=dx,dy,dz (default 0,-0.77,0.64)  FRAC (default 0.7)
set -euo pipefail
C="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tag="$1"
W="${WRIST:-0,-0.77,0.64}"
F="${FRAC:-0.7}"
S="$C/scripts"
w="$C/work"
python3 "$S/rig_c.py" "$C/base/mm7_m438.glb" "$w/body_c_v1.npz" "$w/${tag}_rig0.glb" --mirror-attack --wrist "$W" \
  --wrist-frac "$F" ${CARRY:+--carry "$CARRY"} | tail -1
read -r ROLL TILT < <(python3 -c "import json; r=json.load(open('$w/${tag}_rig0.glb.json'))['wrist']; \
print(r['pickaxe_roll_deg'], ','.join(str(x) for x in r['pickaxe_tilt_axis_deg']))")
python3 "$S/build_pickaxe.py" "$C/props/pickaxe_${tag}.glb" "$C/props/pickaxe_${tag}.json" "$ROLL" "$TILT" | cut -c1-200
python3 "$S/splice_c.py" "$w/${tag}_rig0.glb" "$w/body_c_v2.npz" "$w/parts_v1.npz" "$w/uv_parts_v1.npz" \
  "$w/${tag}_splice0.glb" | cut -c1-200
python3 "$S/grip_c.py" "$w/${tag}_splice0.glb" "$C/props/pickaxe_${tag}.glb" "$w/${tag}_curl.json"
python3 "$S/rig_c.py" "$C/base/mm7_m438.glb" "$w/body_c_v1.npz" "$w/${tag}_rig.glb" --mirror-attack --wrist "$W" \
  --wrist-frac "$F" --curl "$w/${tag}_curl.json" ${CARRY:+--carry "$CARRY"} | tail -1
python3 "$S/splice_c.py" "$w/${tag}_rig.glb" "$w/body_c_v2.npz" "$w/parts_v1.npz" "$w/uv_parts_v1.npz" \
  "$w/${tag}_splice.glb" | cut -c1-200
python3 "$S/arm_clear_c.py" "$w/${tag}_splice.glb" "$C/props/pickaxe_${tag}.glb" "$w/${tag}_armclear.glb"
python3 "$S/prop_clear_c.py" "$w/${tag}_armclear.glb" "$C/props/pickaxe_${tag}.glb" "$w/${tag}_lod0.glb"
ls -la "$w/${tag}_lod0.glb"
