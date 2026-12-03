#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
dest=worlds/mm7/models
mkdir -p "work/cook_source/$dest"
ln -sfn "$PWD/export/mm7_m372.glb" "work/cook_source/$dest/mm7_m372.glb"
python3 ../../../tools/cook_models.py --profile desktop --source work/cook_source --output work/cooked --only "$dest/mm7_m372.glb" >review/gates/cook.log
# Every pre-existing private entry may be hard-linked to assets_dev. Install only by replacement.
python3 - <<'PY'
from pathlib import Path
import shutil,os
root=Path('work/cooked')
for f in root.rglob('*'):
 if f.is_file() and f.suffix in ('.glb','.oytex'):
    d=Path('work/runtime_root')/f.relative_to(root);d.parent.mkdir(parents=True,exist_ok=True)
    t=d.with_suffix('.stage');shutil.copyfile(f,t);os.replace(t,d)
PY
