#!/bin/bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project/../../.."
sides=()
if python3 - "$project" 2>/dev/null <<'VERIFY'
import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]);r=p/'review'
read=lambda f:json.loads((r/f).read_text())
cook=read('before/cook.json')['runtime_sha256']
assert read('before/physical.json')['sha256']==cook==read('parity-and-shadows.json')['before']['mount']
assert len(read('before/gait-traces.json')[0]['phases'])==577
assert len(read('before/limbs-and-torso.json'))==11
assert 'femur_to_distal_samples' in next(iter(read('before/leg-intersections.json')['Walk2'].values()))
assert any(r['version']=='before' for r in read('switches.json'))
with open(p/'work/stage/roots/before/worlds/mm6/models/mm6_spi1.glb','rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==cook
VERIFY
then sides=(after); fi
python3 "$project/scripts/physical.py" "${sides[@]}"
python3 "$project/scripts/clearance.py" "${sides[@]}"
python3 "$project/scripts/floor.py"
python3 "$project/scripts/paint_check.py"
python3 "$project/scripts/study.py"
python3 "$project/scripts/viewer.py"
bash "$project/scripts/browser.sh"
python3 "$project/scripts/parity.py" "${sides[@]}"
python3 "$project/scripts/switches.py" "${sides[@]}"
