set -eu
p=level_generation/creatures/mm7_m178_rework_codex
for side in before after; do
    tools/run_creature_blender.sh "$p/scripts/body_gates.py" "$side" || python3 - "$p" "$side" <<'PY'
import sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[1]);side=sys.argv[2];s=json.loads((p/'review'/side/'body-gates/gates.json').read_text())
f=(p/'export' if side=='after' else p/'work/before_rework')/'mm7_m178.glb'
assert s['status']=='FAIL' and not s['error'] and s['assets'][0]['sha256']==hashlib.sha256(f.read_bytes()).hexdigest() and s['config']['posture']
PY
done
tools/run_creature_blender.sh "$p/scripts/posed.py" after
