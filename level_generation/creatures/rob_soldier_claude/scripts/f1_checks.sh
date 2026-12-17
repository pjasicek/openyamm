#!/usr/bin/env bash
# Non-Blender checks. Run under the lease with one thread and a memory cap.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
r=$(realpath "$c/../..")
g=$c/claude_shared/gltf_venv/bin/python
tools=$c/rise_of_baa/scripts
support=$c/rise_of_baa/grip_audit/fixes/soldier_work
q=$p/work/f1/final
version=${1:-v8}
out=$p/review/gates/f1/$version
mkdir -p "$out"
body=$p/export/rob_soldier_$version.glb
sha256sum "$body" > "$out/sha256.txt"
python3 "$s/f1_clearance.py" "$p/export/rob_soldier_v4.glb" "$body" | tee "$out/clearance.log"
python3 "$r/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$body" | tee "$out/winding.log"
python3 "$c/claude_shared/texture_quality.py" "$body" --json "$out/texq.json" > "$out/texq.log"
python3 "$c/claude_shared/reduction_uv_audit.py" "$body" "$body" --json "$out/reduction_uv.json" > "$out/reduction_uv.log" 2>&1
if grep -E 'escaping +[1-9]' "$out/reduction_uv.log"; then exit 1; fi
python3 "$s/lod_check.py" "$body" > "$out/lod_check.log" 2>&1
"$g" "$s/arm_hand_gate.py" "$body" "$out/arms.json" --side 'L= L ' --side 'R= R ' > "$out/arms.log" 2>&1
grep '^AttackThrust' "$out/arms.log"
prop=$p/export/rob_soldier_spear.glb
"$g" "$tools/grip_audit_gate.py" "$body" --side L --prop "$prop" --node Xbase --clips AttackThrust \
    --json "$out/support.json" > "$out/support.log" 2>&1 || grep -q '^GRIPAUDIT FAIL' "$out/support.log"
python3 "$support/offhand_verdict.py" "$out/support.json" --support "$q/hold.glb.support.json" \
    --clips AttackThrust | tee "$out/locked.log"
grep -q 'support rule: PASS' "$out/locked.log"
"$g" "$support/touch_audit.py" "$body" "$prop" "$q/hold.glb.support.json" AttackThrust | tee "$out/free.log"
grep -q 'TOUCH PASS' "$out/free.log"
for name in spear glaive; do
    "$g" "$tools/grip_audit_gate.py" "$body" --side R --prop "$p/export/rob_soldier_$name.glb" --node Xbase \
        --json "$out/$name.json" > "$out/$name.log" 2>&1 || grep -q '^GRIPAUDIT FAIL' "$out/$name.log"
    tail -1 "$out/$name.log"
done

python3 "$s/f1_verify.py" "$body" "$out" | tee "$out/integrity.log"
