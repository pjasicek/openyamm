#!/usr/bin/env bash
# Lane L6 grip fixes, after (grip_audit_gate.py era): apply the family's scripts/grip_fix.sh to the pre-fix export
# (work/before/rob_<f>_pre_grip.glb) into export/rob_<f>.glb (temp file + rename), check fix(fix(x)) == fix(x), diff it
# (the project's glb_diff.py and l6_channel_diff.py), rebuild the project viewer and shots (l6_reshoot.sh, NOBUILD=1,
# through heavyslot), the gate row (grip_audit/work/run_one.sh <tag>) and check the viewer page. The audit sheet is
# made separately (l6_audit_before_after.sh <tag> <family> after ...).
# Usage: l6_gripfix_after2.sh <family> <token> "<paints>" <sa> <sb> <sc> <letters> <audit tag> <allowed changed nodes>
set -uo pipefail
f=$1; tok=$2; paints=$3; sa=$4; sb=$5; sc=$6; letters=$7; tag=$8; allow=$9
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
pre=$P/work/before/rob_${f}_pre_grip.glb
echo "== apply"
bash "$P/scripts/grip_fix.sh" "$pre" "$P/export/.rob_${f}.glb.gripfix.tmp" || exit 1
mv "$P/export/.rob_${f}.glb.gripfix.tmp" "$P/export/rob_${f}.glb"
echo "== re-apply on the fixed export (idempotent: must equal it)"
bash "$P/scripts/grip_fix.sh" "$P/export/rob_${f}.glb" "$P/work/grip_fix/reapply_check.glb" > /dev/null || exit 1
cmp "$P/export/rob_${f}.glb" "$P/work/grip_fix/reapply_check.glb" && echo "re-apply: identical bytes"
sha256sum "$P/export/rob_${f}.glb"
echo "== glb_diff.py"
python3 "$P/scripts/glb_diff.py" "$pre" "$P/export/rob_${f}.glb" | cut -c1-400
echo "== l6_channel_diff.py"
python3 "$S/l6_channel_diff.py" "$pre" "$P/export/rob_${f}.glb" --allow "$allow" | cut -c1-400
echo "== gate row"
bash "$C/rise_of_baa/grip_audit/work/run_one.sh" "$tag"
grep -v Warn "$C/rise_of_baa/grip_audit/runs/$tag.txt" | tail -12 | cut -c1-230
echo "== viewer and shots"
NOBUILD=1 "$S/heavyslot.sh" 16 bash "$S/l6_reshoot.sh" "$f" "$tok" "$paints" "$sa" "$sb" "$sc" "$letters" 2>&1 | tail -4
echo "== check_viewer"
node "$C/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/" 300 2>&1 | tail -6
