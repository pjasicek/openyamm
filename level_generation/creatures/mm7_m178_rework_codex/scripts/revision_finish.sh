#!/usr/bin/env bash
# Run from this project after the gait, arm and eye corrections have finished.
set -eu
p=level_generation/creatures/mm7_m178_rework_codex
log=work/revision1
scripts/heavy.sh 4 bash -ec '
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/revision_arms.py"
python3 "$p/scripts/revision_floorcheck.py"
python3 "$p/scripts/revision_assemble.py"
python3 "$p/scripts/stage.py"
python3 "$p/scripts/contract.py"
' > "$log/final-stage.log" 2>&1
scripts/heavy.sh 16 bash "$p/scripts/revision_blender.sh" > "$log/final-blender.log" 2>&1 & blender=$!
scripts/heavy.sh 6 bash "$p/scripts/revision_game.sh" > "$log/final-game.log" 2>&1 & game=$!
scripts/heavy.sh 4 bash -ec '
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/revision_contacts.py" "$p/export/mm7_m178.glb" "$p/review/revision1/contacts.json"
bash "$p/scripts/verify_numeric.sh"
python3 "$p/scripts/revision_cooked_eyes.py"
python3 "$p/scripts/class_correspondence.py"
python3 "$p/scripts/revision_clearances.py"
python3 "$p/work/coordinator_verify_resumed.py" mm7_m178 "$p/export/mm7_m178.glb" "$p/review/revision1/verified-source.json"
python3 "$p/work/coordinator_verify_resumed.py" mm7_m178 "$p/export/desktop/worlds/mm7/models/mm7_m178.glb" "$p/review/revision1/verified-cook.json"
bash "$p/scripts/revision_browser.sh"
' > "$log/final-numeric.log" 2>&1 & numeric=$!
fail=0
for job in "$blender" "$game" "$numeric"; do wait "$job" || fail=1; done
test "$fail" = 0
scripts/heavy.sh 4 bash -ec '
p=level_generation/creatures/mm7_m178_rework_codex
for tool in revision_engine_study sheets revision_review_media revision_reconcile revision_gate_figures revision_results revision_handoff; do
    python3 "$p/scripts/$tool.py"
done
' > "$log/final-evidence.log" 2>&1
