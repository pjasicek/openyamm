"""Lane B2: record the cleaned upload masters and the upload GLB of each prepared request in the project's
creature_3d_progress.json under t2r_uploads.<request stem> (sha256 of every file the Meshy job will send), atomically.
Usage: record_uploads.py <project> <request stem> [...]   (e.g. body_a body_c)"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

proj = Path(sys.argv[1])
path = proj / 'creature_3d_progress.json'
state = json.loads(path.read_text())
rec = state.setdefault('t2r_uploads', {})
for stem in sys.argv[2:]:
    req = json.loads((proj / 'requests' / f'retexture_{stem}.json').read_text())
    files = [req['model_url']] + req['multiview_image_urls']
    rec[stem] = {
        'request': f'requests/retexture_{stem}.json',
        'files': {f[len('@file:'):]: hashlib.sha256((proj / f[len('@file:'):]).read_bytes()).hexdigest()
                  for f in files},
        'cleaning': 'alpha >= 240 -> 255, < 8 -> 0, RGB 0 under alpha 0 (lane B2 prep_masters.py)',
        'recorded_by': 'rob_t2r_B2',
        'recorded_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
    }
    print(stem, json.dumps(rec[stem]['files'])[:400])
tmp = path.with_suffix('.json.tmp')
tmp.write_text(json.dumps(state, indent=1) + '\n')
os.replace(tmp, path)
