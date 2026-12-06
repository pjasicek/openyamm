set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/revision_gaits.py"
python3 "$p/scripts/revision_arms.py"
python3 "$p/scripts/revision_rigcheck.py" "$p/work/revision1/arms.glb"
python3 "$p/scripts/revision_assemble.py"
python3 "$p/scripts/stage.py"
python3 "$p/scripts/contract.py"
python3 "$p/scripts/revision_contacts.py" "$p/export/mm7_m178.glb" "$p/review/revision1/contacts.json"
