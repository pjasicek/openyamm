#!/usr/bin/env bash
# Far LODs (LOD2/3) of work/body_detailed.glb through lod_repair_claude (run v_c1_hellwyrm); copies the chosen
# candidate to export/hh_hellwyrm.glb. Run in a hive slot.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude
LR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude
cd "$P"
LOD_REPAIR_PYTHON=$LR/venv/bin/python LOD_REPAIR_RUN=v_c1_hellwyrm $LR/venv/bin/python $LR/scripts/repair.py \
  --world hesper --source work/body_detailed.glb hh_hellwyrm > work/lod_repair.log 2>&1 || true
tail -6 work/lod_repair.log
python3 - <<'PY'
import json, shutil
from pathlib import Path
w = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/work/v_c1_hellwyrm/hh_hellwyrm')
r = json.loads((w / 'result.json').read_text())
print('LOD_RESULT', json.dumps({k: r[k] for k in r if k in ('chosen', 'passed', 'accepted', 'step', 'scores')})[:600])
step = r.get('chosen') or r.get('step')
src = w / f'{step}.glb'
shutil.copy2(src, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hellwyrm_claude/export/hh_hellwyrm.glb')
print('EXPORTED', src)
PY
