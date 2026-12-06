set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/revision_gaits.py"
python3 "$p/scripts/revision_arms.py"
python3 "$p/scripts/revision_rigcheck.py" "$p/work/revision1/arms.glb"
python3 "$p/scripts/revision_contacts.py" "$p/work/revision1/arms.glb" "$p/work/revision1/quick.json"
