#!/usr/bin/env bash
# Run under rise_of_baa/scripts/heavyslot.sh 16 with this project's lease and the frozen v9 in work/fidget/pre/.
# Rebuild and compare, leaving export/ untouched. For the visual comparison run fidget_proof.py on the review server.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=$(realpath "$(dirname "$0")/..")
c=$(dirname "$p")
repo=$(realpath "$c/../..")
s="$c/claude_shared"
g="$s/gltf_venv/bin/python"
w="$p/work/fidget"
m="$w/rob_witch.glb"
wand="$p/export/rob_witch_wand.glb"
cmp "$w/pre/rob_witch_wand.glb" "$wand"
mkdir -p "$w/shared" "$w/motion"
"$g" "$p/scripts/fidget_clear.py" "$p/work/floor_v9.glb" "$p/work/floor_v10.glb"
"$g" "$repo/tools/split_attachment.py" "$p/work/floor_v10.glb" --joint Wand --body "$m" --attachment "$w/wand_v10.glb"
cmp "$p/work/wand_v9.glb" "$w/wand_v10.glb"
"$g" "$p/scripts/fidget_clear.py" --verify "$w/pre/rob_witch.glb" "$m"
"$g" "$p/scripts/fidget_web.py" "$w/pre/rob_witch.glb" "$m" | tee "$w/check_web.log"
for folder in "$w/pre" "$w"; do
    "$g" "$p/scripts/mirror_names.py" "$folder/rob_witch.glb" "$folder/mirrored.glb"
    "$g" "$c/rise_of_baa/scripts/grip_audit_gate.py" "$folder/mirrored.glb" \
        --prop "$wand" --node Wand --json "$folder/grip.json" > "$folder/grip.log" 2>&1
    grep '^GRIPAUDIT PASS' "$folder/grip.log"
done
"$g" "$p/scripts/arm_hand_gate.py" "$p/work/floor_v10.glb" "$w/arm_hand_v10.json" --side "L= L " --side "R= R " \
    --outer-only --arm-names Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Wand
"$g" "$s/motion_audit.py" "$m" --out "$w/motion"
"$g" "$s/texture_quality.py" "$m" --json "$w/texture.json"
"$g" "$s/reduction_uv_audit.py" "$m" "$p/export/rob_witch_lod0.glb" --json "$w/reduction_uv.json"
"$g" "$p/scripts/floor_gait.py" "$m" "$w/floor_gait.json"
"$g" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$m"
bash "$s/gates/run_gates.sh" "$m" --config "$p/gates.json" --out "$w/shared" > "$w/shared.log" 2>&1 \
    || grep '^GATES FAIL:' "$w/shared.log"
"$g" "$p/scripts/fidget_audit.py" | tee "$w/check_gates.log"
