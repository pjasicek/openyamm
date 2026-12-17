#!/usr/bin/env bash
# Lane F1: collect the swordsman's gate numbers and sheets into audit_20261212/swordsman/fix_F1/.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_swordsman_claude/work/grip
out=$repo/level_generation/creatures/rise_of_baa/audit_20261212/swordsman/fix_F1
mkdir -p "$out/gates"
cp "$A/fixes/swordsman_before_after.png" "$out/grip_gate_sheet_before_after.png"
for t in swordsman_f1before swordsman_r2full swordsman_r2t75 swordsman_r2t65 bar1_f1ref crusader_after; do
    [ -f "$A/fixes/${t}_sheet.png" ] && cp "$A/fixes/${t}_sheet.png" "$out/palmview_${t}.png"
done
for t in swordsman swordsman_r2full swordsman_r2t75 swordsman_r2t65; do
    cp "$A/runs/$t.txt" "$out/gates/grip_$t.txt"
done
cp "$A/fixes/swordsman_r2full/"*.log "$out/gates/"
cp "$P/fist_r2full.log" "$P/fist_r2t75.log" "$P/fist_r2t65.log" "$out/gates/"
sha256sum "$P/fist_r2full.glb" "$repo/assets_source/engine/models/rob_swordsman.glb" > "$out/gates/sha256.txt"
ls "$out" "$out/gates"
