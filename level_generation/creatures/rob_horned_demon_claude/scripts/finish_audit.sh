#!/bin/bash
# Continue after f3_rebuild_hd.sh without changing the original reference textures.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
w=work/f3/f5
s=../rise_of_baa/scripts
n=rob_horned_demon
python3 scripts/elbow_skin.py "export/${n}_lods_shadowfix.glb"
cp textures/hd_ramps.json textures/hd_head_region_mask.png "$w/"
bash scripts/materials_hd.sh "$w/skin.glb" "$w" "$w/paint.glb" "$w"
python3 "$s/corpse_fix.py" solve "$w/paint.glb" scripts/settle_hd.json "$w/settle.keys.json" > "$w/solve.log"
python3 "$s/corpse_fix.py" apply "$w/paint.glb" "$w/settled.glb" "$w/settle.keys.json"
python3 scripts/split_wrist.py "$w/settled.glb" "$w/final.glb"
python3 "$s/graft_seam_gate.py" "$w/final.glb" --inner --json "$w/seam.json"
python3 "$s/corpse_check.py" --family horned_demon --override "engine/models/$n.glb=$PWD/$w/final.glb" \
   --json "$w/corpse.json"
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$w/final.glb"
sha256sum "$w/final.glb"
