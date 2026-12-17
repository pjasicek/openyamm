#!/usr/bin/env bash
# Final LODs of the Wolf Raider (orchestrator 2026-12-11: 0 faces off their charts at every LOD).
# 1. LOD1 by build_actor_lods.py with escape-sphere rounds (after rob_bear_claude/scripts/lod1_loop.sh): the LOD0
#    vertices round every escaping LOD1 face are held until reduction_uv_audit.py finds none.
# 2. Shadow LODs tucked in, winding fix (as build_runtime.sh).
# 3. LOD2/LOD3 by lod_repair_claude/scripts/repair.py (own far textures, ladder), run kept in
#    lod_repair_claude/work/<run>/rob_wolf_raider; the chosen step becomes export/rob_wolf_raider.glb.
# 4. Winding, reduction_uv_audit (json work/reduction_uv_audit_final.json), bone audit.
# Needs export/rob_wolf_raider_runtime_lod0.glb and work/wr_body_tex.glb from build_runtime.sh.
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude
repo=/home/pjasicek/github/OpenYAMM
C=$repo/level_generation/creatures
G="$C/claude_shared/gltf_venv/bin/python"; n=rob_wolf_raider; N=WolfRaider
L=$C/lod_repair_claude
src=$here/export/${n}_runtime_lod0.glb; lods=$here/export/${n}_lods.glb
sph=$here/work/lod1_protect_spheres.json
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
echo "[]" > "$sph"
ok=0
for round in 1 2 3 4 5 6 7 8; do
  EXTRA_PROTECT="$sph" SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 bash "$here/scripts/B.sh" build_actor_lods.py \
    "$src" "$lods" --mesh-node $N --max-influences 4 | grep -E "PROTECT|LOD triangles" | head -3 || true
  "$G" "$C/claude_shared/reduction_uv_audit.py" "$lods" "$here/work/wr_body_tex.glb" --json "$here/work/lod1_audit.json" \
    2>&1 | grep "LOD1" | cut -c1-150 || true
  e=$(python3 -c "import json; d=json.load(open('$here/work/lod1_audit.json')); print(sum(p['escaping'] for p in list(d['nodes'].values())[0][1]))")
  echo "ROUND $round LOD1 escaping $e"
  if [[ "$e" == "0" ]]; then ok=1; break; fi
  python3 "$here/scripts/lod1_escape_spheres.py" "$here/work/lod1_audit.json" "$sph"
done
[[ $ok == 1 ]] || { echo "LOD1 still escaping"; exit 1; }
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$lods" "$here/work/${n}_shadowfix.glb" $N | tail -1 | cut -c1-160
Q "$G" "$here/scripts/fix_winding.py" "$here/work/${n}_shadowfix.glb" "$here/work/${n}_lod1fixed.glb" | tail -1 | cut -c1-160
export LOD_REPAIR_RUN=rob_wolf_raider_$(date +%Y%m%d_%H%M%S)
export LOD_REPAIR_PYTHON=$L/venv/bin/python
echo "RUN $LOD_REPAIR_RUN"
bash "$C/rise_of_baa/scripts/heavyslot.sh" 12 python3 "$L/scripts/repair.py" --source "$here/work/${n}_lod1fixed.glb" "$n" > "$here/work/lod_repair.log" 2>&1 || true
W=$L/work/$LOD_REPAIR_RUN/$n
chosen=$(python3 -c "import json; r = json.load(open('$W/result.json')); print(r['chosen'], r['passed'], r['accepted'])")
echo "CHOSEN $chosen"
step=${chosen%% *}
cp "$W/$step.glb" "$here/export/${n}.glb"
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/${n}.glb" | tail -1
"$G" "$C/claude_shared/reduction_uv_audit.py" "$here/export/${n}.glb" "$here/work/wr_body_tex.glb" \
  --json "$here/work/reduction_uv_audit_final.json" 2>&1 | grep -E "LOD[0-3]" | cut -c1-160
python3 "$C/claude_shared/bone_length_audit.py" "$here/export/${n}.glb" | tail -2 | cut -c1-160
sha256sum "$here/export/${n}.glb"
echo LOD_FINAL_DONE
