#!/usr/bin/env bash
# Lane F1 (brute goblin): proof files into audit_20261212/brute_goblin/fix_F1/, the installed fist's gate under the
# new front-cover limit, and the candidate into the project's export (the old export kept once). Not installed.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
A=$repo/level_generation/creatures/rise_of_baa/grip_audit
P=$repo/level_generation/creatures/rob_brute_goblin_claude
out=$repo/level_generation/creatures/rise_of_baa/audit_20261212/brute_goblin/fix_F1
mkdir -p "$out/gates"
cp "$A/fixes/goblin_flail_before_after.png" "$out/grip_gate_sheet_before_after.png"
cp "$A/fixes/goblin_f1a_sheet.png" "$out/palmview_goblin_f1a.png"
cp "$A/runs/goblin_f1a.txt" "$out/gates/grip_goblin_f1a.txt"
cp "$A/fixes/goblin_f1a/"*.log "$out/gates/"
cp "$P/work/grip_f1/fist_f1a.log" "$P/work/grip_f1/restore_f1a.log" "$out/gates/"
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py" "$P/export/rob_brute_goblin.glb" --side R \
    --prop "$P/base/rob_brute_goblin_flail.glb" --node Sword > "$out/gates/grip_installed_new_limits.txt" 2>&1 || true
cp --update=none "$P/export/rob_brute_goblin.glb" "$P/work/grip_f1/rob_brute_goblin_export_before_f1.glb"
cp "$P/work/grip_f1/cand_f1a.glb" "$P/export/rob_brute_goblin.glb.tmp"
mv "$P/export/rob_brute_goblin.glb.tmp" "$P/export/rob_brute_goblin.glb"
sha256sum "$P/work/grip_f1/cand_f1a.glb" "$P/export/rob_brute_goblin.glb" \
    "$repo/assets_source/engine/models/rob_brute_goblin.glb" | tee "$out/gates/sha256.txt"
grep -E "^Standing|GRIPAUDIT" "$out/gates/grip_installed_new_limits.txt"
