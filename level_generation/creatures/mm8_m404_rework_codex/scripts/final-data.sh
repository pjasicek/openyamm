set -eu
p=level_generation/creatures/mm8_m404_rework_codex
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$p/scripts/fit.py"
python3 "$p/scripts/hands.py"
python3 "$p/scripts/contacts.py"
bash "$p/scripts/audit.sh" before
bash "$p/scripts/audit.sh" after
python3 "$p/scripts/stage.py" candidate
python3 "$p/scripts/contracts.py"
python3 "$p/scripts/viewer.py"
python3 "$p/scripts/surface.py"
python3 "$p/scripts/silhouettes.py"
python3 "$p/scripts/dense.py"
