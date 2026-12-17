#!/usr/bin/env python3
"""Lane B3: before a submit, check every prepared T2R request still matches what b3_prep_request.py recorded: the upload
GLB's sha256 and each cleaned master's sha256 (creature_3d_progress.json "t2r_uploads").
Usage: b3_check_requests.py <family> [<family> ...]"""
import hashlib
import json
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


bad = 0
for fam in sys.argv[1:]:
    p = C / f'rob_{fam}_claude'
    ups = json.loads((p / 'creature_3d_progress.json').read_text()).get('t2r_uploads', {})
    for name, rec in ups.items():
        req = json.loads((p / 'requests' / f'{name}.json').read_text())
        problems = []
        glb = req['model_url'].removeprefix('@file:')
        for k, v in rec.items():
            if k.endswith('sha256') and 'glb' in k and sha(p / glb) != v:
                problems.append(f'{k} differs')
        files = [u.removeprefix('@file:') for u in req['multiview_image_urls']]
        upl = {Path(k).name: v for k, v in rec.get('uploaded', {}).items()} if isinstance(rec.get('uploaded'), dict) \
            else {}
        for f in files:
            if not (p / f).exists():
                problems.append(f'missing {f}')
            elif upl and Path(f).name in upl and sha(p / f) != upl[Path(f).name]:
                problems.append(f'{f} changed')
        bad += bool(problems)
        print(fam, name, glb, sha(p / glb)[:8], 'OK' if not problems else problems, 'submitted', rec.get('submitted'))
sys.exit(1 if bad else 0)
