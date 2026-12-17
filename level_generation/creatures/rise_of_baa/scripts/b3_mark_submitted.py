#!/usr/bin/env python3
"""Lane B3: after b3_submit.sh, mark each prepared request in creature_3d_progress.json "t2r_uploads" as submitted
with its Meshy job (<request>_v1), task id and status (atomic write, file mode kept).
Usage: b3_mark_submitted.py <family> [<family> ...]"""
import json
import os
import sys
import tempfile
from pathlib import Path

C = Path(__file__).resolve().parents[2]
for fam in sys.argv[1:]:
    path = C / f'rob_{fam}_claude' / 'creature_3d_progress.json'
    d = json.loads(path.read_text())
    jobs = d['meshy']['jobs']
    for name, rec in d.get('t2r_uploads', {}).items():
        job = jobs.get(f'{name}_v1')
        if not job:
            continue
        rec.update({'submitted': True, 'job': f'{name}_v1', 'task_id': job.get('task', {}).get('id') or
                    job.get('task_id'), 'status': job['status']})
        print(fam, name, rec['job'], rec['task_id'], rec['status'])
    mode = path.stat().st_mode & 0o777
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix='.tmp')
    with os.fdopen(fd, 'w') as f:
        json.dump(d, f, indent=1)
        f.write('\n')
    os.chmod(tmp, mode)
    os.replace(tmp, path)
