"""tt.py key=value ...: change face_targets.json"""
import json, sys
from pathlib import Path
p = Path(__file__).with_name('face_targets.json'); j = json.loads(p.read_text())
for a in sys.argv[1:]:
    k, v = a.split('=')
    for q in ([k.replace('*', s, 1) for s in 'lr'] if k.startswith('*') else [k]): j[q] = float(v)
p.write_text(json.dumps(j, indent=1))
