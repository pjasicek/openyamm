#!/usr/bin/env bash
# Lane F1 (gorgon): proof files into audit_20261212/gorgon/fix_F1/, the candidate into the project's export (the old
# export kept once as work/grip_f1/rob_gorgon_export_before_f1.glb). Not installed.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_gorgon_claude
out=$repo/level_generation/creatures/rise_of_baa/audit_20261212/gorgon/fix_F1
mkdir -p "$out/gates"
cp "$A/fixes/gorgon_before_after.png" "$out/grip_gate_sheet_before_after.png"
cp "$A/runs/gorgon_f1.txt" "$out/gates/grip_gorgon_f1.txt"
cp "$A/fixes/gorgon_f1/"*.log "$out/gates/"
cp "$P/work/grip_f1/gate_v3.txt" "$out/gates/grip_with_string_v3.txt"
cp "$P/work/grip_f1/fist_v3.log" "$P/work/grip_f1/follow_v3.log" "$out/gates/"
CLIPS=Attack "$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python" \
    "$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py" "$repo/assets_source/engine/models/rob_gorgon.glb" \
    --side L --prop "$repo/assets_source/worlds/mm7/models/mm7_m282_bow.glb" --node Bow --string-joints '^String' \
    > "$out/gates/grip_with_string_installed.txt" 2>&1 || true
cp -n "$P/export/rob_gorgon.glb" "$P/work/grip_f1/rob_gorgon_export_before_f1.glb"
cp "$P/work/grip_f1/cand_v3.glb" "$P/export/rob_gorgon.glb.tmp"
mv "$P/export/rob_gorgon.glb.tmp" "$P/export/rob_gorgon.glb"
sha256sum "$P/work/grip_f1/cand_v3.glb" "$P/export/rob_gorgon.glb" "$repo/assets_source/engine/models/rob_gorgon.glb" \
    | tee "$out/gates/sha256.txt"
