#!/usr/bin/env bash
# Lane B3 (T2R): install gates of a family's R candidate (export/rob_<f>.glb after the far-LOD repair), logs in
# review/gates/final/: winding, texture quality, LOD check, reduction UV audit, clips_unchanged against the T export
# and against the base, the review check and check_viewer.mjs on the project viewer (rebuilt by b3_viewer.py).
# l6_gates.sh's shared Blender gates are left out: they are written for the B_* humanoid rig (hands, fingers, props),
# and an R keeps the T version's geometry, rig and clips (clips_unchanged proves that here).
# Run through heavyslot.sh 16. Usage: b3_gates.sh <family>
set -u
f=$1
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_${f}_claude
T=$(python3 -c "import json; print(json.load(open('$P/work/lease_t2r.txt'))['token'])")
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
for t in "$P"/work/before_t2r/rob_${f}_t.glb; do
    python3 $C/rise_of_baa/scripts/clips_unchanged.py "$t" "$E" > "$G/clips_vs_t.txt" 2>&1
    rc=$?   # before the echo: its $(basename) would reset $?
    echo "clips_unchanged vs $(basename "$t") rc $rc (mesh bytes differ by the new UV seams; clips and skin: see the file)"
    python3 $C/rise_of_baa/scripts/b3_weights_match.py "$t" "$E" > "$G/weights_vs_t.txt" 2>&1
    rc=$?
    echo "weights_match vs $(basename "$t") rc $rc (LOD0 positions, joints, weights and triangles)"
done
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
python3 $C/rise_of_baa/scripts/clips_unchanged.py "$P/base/$stem.glb" "$E" > "$G/clips_vs_base.txt" 2>&1
echo "clips_unchanged vs base rc $?"
timeout 900 python3 $R/tools/run_creature_review.py --project "$P" --token "$T" check > "$G/check.log" 2>&1
echo "check rc $?"
timeout 600 node $C/claude_shared/check_viewer.mjs \
    "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/" 300 > "$G/check_viewer.log" 2>&1
echo "check_viewer rc $?"
