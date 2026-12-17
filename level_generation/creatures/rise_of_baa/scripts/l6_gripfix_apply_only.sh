#!/usr/bin/env bash
# Lane L6: only the apply step of l6_gripfix_after2.sh (no viewer rebuild): the family's scripts/grip_fix.sh on the
# pre-fix export into export/rob_<f>.glb (temp file + rename) and the sha256. l6_gripfix_after2.sh later repeats it
# with the same bytes (the fix is deterministic).
# Usage: l6_gripfix_apply_only.sh <family>
set -euo pipefail
f=$1
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
bash "$P/scripts/grip_fix.sh" "$P/work/before/rob_${f}_pre_grip.glb" "$P/export/.rob_${f}.glb.applyonly.tmp" > /dev/null
mv "$P/export/.rob_${f}.glb.applyonly.tmp" "$P/export/rob_${f}.glb"
sha256sum "$P/export/rob_${f}.glb"
