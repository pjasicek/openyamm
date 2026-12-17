#!/usr/bin/env bash
# Lane L6: the install gates of a wave-1 R family's export (export/rob_<f>.glb, after the far-LOD repair), logs in
# review/gates/final/: winding, texture quality, LOD check, reduction UV audit, shared Blender gates (gates.json,
# l6_gates_json.py), the review check and check_viewer.mjs on the project viewer. Run through heavyslot.sh 16.
# Usage: l6_gates.sh <family> <lease token>
set -u
f=$1
T=$2
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_${f}_claude
G=$P/review/gates/final
mkdir -p "$G"
E=$P/export/rob_$f.glb
sha256sum "$E" > "$G/sha256.txt"
python3 $R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$E" > "$G/winding.log" 2>&1
echo "winding rc $?"
python3 $C/claude_shared/texture_quality.py "$E" --json "$G/texq.json" > "$G/texq.log" 2>&1
echo "texq rc $?"
(cd "$P" && timeout 1200 python3 scripts/lod_check.py "$E") > "$G/lod_check.log" 2>&1
echo "lod_check rc $?"
timeout 1500 python3 $C/claude_shared/reduction_uv_audit.py "$E" "$E" --json "$G/reduction_uv.json" \
    > "$G/reduction_uv.log" 2>&1
echo "reduction_uv rc $?"
[[ -f $P/gates.json ]] || python3 $C/rise_of_baa/scripts/l6_gates_json.py "$f"
$R/tools/run_creature_blender.sh --token "$T" level_generation/creatures/rob_${f}_claude/scripts/gates_blender.py \
    "$E" --config "$P/gates.json" --out "$G/shared" > "$G/shared.log" 2>&1
echo "shared rc $?"
timeout 900 python3 $R/tools/run_creature_review.py --project "$P" --token "$T" check > "$G/check.log" 2>&1
echo "check rc $?"
timeout 600 node $C/claude_shared/check_viewer.mjs \
    "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/" 300 > "$G/check_viewer.log" 2>&1
echo "check_viewer rc $?"
