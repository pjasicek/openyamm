#!/usr/bin/env bash
# Rebuild from the pre-F5 Druid. Set CREATURE_3D_TOKEN to the current project lease.
set -euo pipefail
p="$(dirname "$(dirname "$(realpath "$0")")")"
c="$(dirname "$p")"
r="$c/rise_of_baa"
if [[ ${1:-} != --in-slot ]]; then
    exec "$r/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
repo="$(dirname "$(dirname "$c")")"
s="$p/scripts"
w="$p/work/resume"
g="$p/review/gates/f5"
py="$c/claude_shared/gltf_venv/bin/python"
lr="$c/lod_repair_claude"
src="$w/pre/rob_druid.glb"
dst="$p/export/rob_druid.glb"
mkdir -p "$g"
if [[ ${1:-} != capture ]]; then
    "$py" "$s/f5_paint.py" "$src" "$w/f5.glb"
    "$py" "$r/lanes/b2/b2_lod1.py" druid "$w/f5.glb" "$w/f5_lod.glb"
    "$lr/venv/bin/python" "$lr/scripts/fix_variant_maps.py" "$w/f5_lod.glb" "$w/f5_maps.glb" \
      --all --param "$lr/work/rob_druid_20261211_123207/rob_druid/r25_12.built.glb"
    "$py" "$s/f5_paint.py" --far "$w/f5_lod.glb" "$w/f5_maps.glb" "$w/f5_final.glb"
    "$py" "$s/f5_check.py" "$src" "$w/f5_final.glb" | tee "$g/unchanged.log"
    cp "$w/f5_final.glb" "$dst"
    sha256sum "$src" "$dst" > "$g/sha256.txt"
    "$py" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$dst" | tee "$g/winding.log"
    "$py" "$c/claude_shared/texture_quality.py" "$dst" --json "$g/texq.json" | tee "$g/texq.log"
    "$py" "$c/claude_shared/reduction_uv_audit.py" "$dst" "$src" --json "$g/reduction_uv.json" | tee "$g/reduction_uv.log"
    "$py" "$s/arm_hand_gate.py" "$dst" "$g/arm_hand.json" --side L=_L_ --side R=_R_ > "$g/arm_hand.log"
    diff <(jq -S '.clips' "$p/review/gates/final/cand/arm_hand.json") <(jq -S '.clips' "$g/arm_hand.json")
    "$c/claude_shared/gates/run_gates.sh" "$dst" --config "$p/gates.json" --out "$g/shared" > "$g/shared.log" 2>&1 \
        || grep -q '^GATES FAIL:' "$g/shared.log"
    python3 "$s/gates_vs_base.py" "$g/shared/gates.json" "$p/review/gates/final/cand/shared/gates.json" | tee "$g/diff.log"
fi
python3 "$r/audit_20261212/scripts/fix_capture_f4.py" druid --lane f5 \
    "rob_druid_a_installed=$dst@rob_druid_a" "rob_druid_b_installed=$dst@rob_druid_b" \
    "rob_druid_c_installed=$dst@rob_druid_c" --prop Spear=assets_source/worlds/mm7/models/mm7_m218_spear.glb
node "$c/claude_shared/check_viewer.mjs" \
    http://127.0.0.1:8912/level_generation/creatures/rise_of_baa/audit_20261212/druid/fix_f5/viewer/index.html 180 \
    > "$g/viewer.json"
jq -e '.switched==33 and (.failed|length)==0' "$g/viewer.json"
