#!/usr/bin/env bash
# Lane L6 grip fixes: re-write a family's export from its pre-fix copy with the current grip_fix.sh (after a change to
# the apply scripts that touches only accessor min/max, so the viewer needs no rebuild), check fix(fix(x)) == fix(x),
# run both diffs and print the export's sha256.
# Usage: l6_gripfix_reapply.sh <family> <allowed changed nodes, comma separated>
set -uo pipefail
f=$1; allow=$2
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
pre=$P/work/before/rob_${f}_pre_grip.glb
out=$P/export/rob_${f}.glb
bash "$P/scripts/grip_fix.sh" "$pre" "$P/export/.rob_${f}.glb.gripfix.tmp" || exit 1
python3 "$S/l6_pose_compare.py" "$out" "$P/export/.rob_${f}.glb.gripfix.tmp" | tail -3
mv "$P/export/.rob_${f}.glb.gripfix.tmp" "$out"
bash "$P/scripts/grip_fix.sh" "$out" "$P/work/grip_fix/reapply_check.glb" > /dev/null || exit 1
cmp "$out" "$P/work/grip_fix/reapply_check.glb" && echo "re-apply: identical bytes"
python3 "$P/scripts/glb_diff.py" "$pre" "$out" | tail -4
python3 "$S/l6_channel_diff.py" "$pre" "$out" --allow "$allow" | tail -6
sha256sum "$out"
