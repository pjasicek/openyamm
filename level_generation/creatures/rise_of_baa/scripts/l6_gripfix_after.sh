#!/usr/bin/env bash
# Lane L6 grip fixes, after: apply the family's scripts/grip_fix.sh to the pre-fix export (work/before/
# rob_<f>_pre_grip.glb) into export/rob_<f>.glb (temp file + rename), diff it (the project's glb_diff.py and
# l6_channel_diff.py), rebuild the project viewer and shots (l6_reshoot.sh, NOBUILD=1, through heavyslot), write the
# after grip sheet (grip_sheet.py on the new viewer GLB, every clip at 48 fps) and check the viewer page.
# Usage: l6_gripfix_after.sh <family> <token> "<paints>" <sa> <sb> <sc> <letters> <sheet tier> <hand> <finger> <prop>
#        <allowed changed nodes, comma separated>
set -uo pipefail
f=$1; tok=$2; paints=$3; sa=$4; sb=$5; sc=$6; letters=$7; tier=$8; hand=$9; finger=${10}; prop=${11}; allow=${12}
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
echo "== glb_diff.py (texture-pass checker: nodes / sampler outputs are the intended grip channels)"
python3 "$P/scripts/glb_diff.py" "$pre" "$P/export/rob_${f}.glb"
echo "== l6_channel_diff.py"
python3 "$S/l6_channel_diff.py" "$pre" "$P/export/rob_${f}.glb" --allow "$allow"
echo "== viewer and shots"
NOBUILD=1 "$S/heavyslot.sh" 16 bash "$S/l6_reshoot.sh" "$f" "$tok" "$paints" "$sa" "$sb" "$sc" "$letters" 2>&1 | tail -4
echo "== after grip sheet"
timeout 2400 python3 "$C/rob_crusader_claude/scripts/grip_sheet.py" "$P/review/viewer/rob_${f}_${tier}_candidate.glb" \
    "$P/review/gates/grip/after_${prop}" --hand "$hand" --prop "$prop" --finger "$finger" 2>&1 | grep -v Warning | tail -14 | cut -c1-220
echo "== check_viewer"
node "$C/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/" 300 2>&1 | tail -6
