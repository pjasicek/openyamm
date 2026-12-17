#!/usr/bin/env bash
# Lane B2 (T->R): gates and shots after b2_build.sh, l6_lod.sh and the b2_lod1.py UV pass.
# Winding, clip signatures vs the base copy, all LOD UV escapes (reduction_uv_audit), viewer + check_viewer, the same
# shots as the T review (scripts/shots_t2r.txt: one shot spec suffix per line, "<suffix>:<clip>:<s>:<view>:<focus>",
# and an optional line "maestro <pairs>"), tiers_vs_maestro and the before/after sheet.
# Usage: b2_round.sh <family>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
C=$repo/level_generation/creatures
S=$C/rise_of_baa/scripts
f=$1
P=$C/rob_${f}_claude
G=$P/export/rob_$f.glb
token=$(cat "$P/work/lease_t2r.txt")
echo "== $f $(sha256sum "$G" | cut -c1-16)"
echo "-- winding"; python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$G" 2>&1 | tail -n 2
# Variant mapping and UV splits change by design, so check the clip signature and indexed corners separately.
python3 "$C/rise_of_baa/lanes/b2/b2_verify.py" "$f"
echo "-- uv audit"; python3 "$C/claude_shared/reduction_uv_audit.py" "$G" "$G" --json "$P/work/uv_audit_t2r.json" 2>&1 | tail -n 6
jq -e 'all(.nodes[]; length == 4) and all(.nodes[][][]; .escaping == 0)' "$P/work/uv_audit_t2r.json"
echo "-- texq"; python3 "$C/claude_shared/texture_quality.py" "$G" --json "$P/work/texture_quality_t2r.json" 2>&1 | sed -n '1,3p' | cut -c1-250
echo "-- viewer"; python3 "$S/t2r_viewer.py" "$f" 2>&1 | tail -n 2
if [[ $f == serpentfly ]]; then
    python3 "$C/rise_of_baa/lanes/b2/wingproof.py" "$P/review/viewer/rob_serpentfly_c_candidate.glb" \
        "$P/review/wing_albedo.png"
fi
node "$C/claude_shared/check_viewer.mjs" \
  "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/index.html" 120 > "$P/work/check_viewer.json"
echo "check_viewer exit $?"; grep -E "\"switched\"|\"failed\"" "$P/work/check_viewer.json" | head -n 4
echo "-- shots"
mapfile -t specs < <(grep -v '^maestro' "$P/scripts/shots_t2r.txt" | grep -v '^#' | grep -v '^$')
pairs=$(grep '^maestro' "$P/scripts/shots_t2r.txt" | cut -d' ' -f2- || true)
CREATURE_3D_TOKEN=$token bash "$S/family_shots.sh" "$f" abc "${specs[@]}" 2>&1 | grep -c WROTE
python3 "$S/tiers_vs_maestro.py" "$f" ${pairs:-0=standing_front 1=standing_quarter 2=standing_right} 2>&1 | tail -n 1
python3 "$C/rise_of_baa/lanes/b2/before_after.py" "$f" 2>&1 | tail -n 1
