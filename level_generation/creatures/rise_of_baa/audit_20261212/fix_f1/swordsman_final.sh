#!/usr/bin/env bash
# Lane F1 (swordsman): the chosen candidate (work/fingers/fist_<v>.glb) through the grip lane's before/after gates,
# the audit's panels re-captured (fix_capture_f4.py), proof into audit_20261212/swordsman/fix_F1/, then the candidate
# into the project's export (the old export kept once as work/fingers/rob_swordsman_export_before_f1.glb).
# Usage: swordsman_final.sh <v>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_swordsman_claude
out=$repo/level_generation/creatures/rise_of_baa/audit_20261212/swordsman/fix_F1
v=$1
C=level_generation/creatures/rob_swordsman_claude/work/fingers/fist_$v.glb
bash "$A/fixes/after.sh" swordsman "swordsman_$v" rob_swordsman_claude Sword "Bip01 R Hand" "L= L " "R= R " \
    > "$P/work/fingers/after_$v.log" 2>&1
grep -E "held frames|GRIPAUDIT" "$P/work/fingers/after_$v.log" | cut -c1-200
timeout 2400 python3 "$repo/level_generation/creatures/rise_of_baa/audit_20261212/scripts/fix_capture_f4.py" swordsman \
    "rob_swordsman_a_installed=$C@rob_swordsman_a" "rob_swordsman_b_installed=$C@rob_swordsman_b" \
    --topics grip,attack_strip,hands --lane F1 --prop Sword=assets_source/worlds/mm7/models/mm7_m406_sword.glb \
    2>&1 | grep -E "SHOTS|CAPTURE"
mkdir -p "$out/gates"
cp "$A/fixes/swordsman_before_after.png" "$out/grip_gate_sheet_before_after.png"
cp "$A/fixes/swordsman_f1before_sheet.png" "$out/palmview_before.png"
cp "$A/fixes/swordsman_${v}_sheet.png" "$out/palmview_after_$v.png"
cp "$A/fixes/bar1_f1ref_sheet.png" "$out/palmview_bar1_reference.png"
cp "$A/runs/swordsman.txt" "$out/gates/grip_before.txt"
cp "$A/runs/swordsman_$v.txt" "$out/gates/grip_after_$v.txt"
cp "$A/fixes/swordsman_$v/"*.log "$out/gates/"
cp "$P/work/fingers/fist_$v.log" "$out/gates/"
cp "$P/review/gates/f1/"*.log "$out/gates/"
python3 "$P/scripts/gates_vs_base.py" "$P/review/gates/f1/cand/shared/gates.json" \
    "$P/review/gates/final/cand/shared/gates.json" > "$out/gates/shared_vs_installed.txt" 2>&1
cp --update=none "$P/export/rob_swordsman.glb" "$P/work/fingers/rob_swordsman_export_before_f1.glb"
cp "$repo/$C" "$P/export/rob_swordsman.glb.tmp"
mv "$P/export/rob_swordsman.glb.tmp" "$P/export/rob_swordsman.glb"
sha256sum "$repo/$C" "$P/export/rob_swordsman.glb" "$repo/assets_source/engine/models/rob_swordsman.glb" \
    | tee "$out/gates/sha256.txt"
