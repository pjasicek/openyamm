#!/usr/bin/env python3
"""A review viewer comparing a model's installed look (authored normalTexture.scale) with the cooked normal strength
(apply_cooked_normal_scale.py): copies the project's viewer page and manifest into <out dir> with two models,
<id>_authored and <id>_cooked. Usage: relief_viewer.py <project viewer dir> <viewer glb name> <cooked runtime glb> <out>"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

src, glb_name, cooked, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
out.mkdir(parents=True, exist_ok=True)
for f in ('index.html', 'review.js'):
    shutil.copy(src / f, out / f)
(out / 'feedback').mkdir(exist_ok=True)
(out / 'feedback' / 'user_feedback.json').write_text('{"findings": []}\n')
stem = Path(glb_name).stem
shutil.copy(src / glb_name, out / f'{stem}_authored.glb')
subprocess.run([sys.executable, str(Path(__file__).with_name('apply_cooked_normal_scale.py')), cooked, str(src / glb_name),
                str(out / f'{stem}_cooked.glb')], check=True)
man = json.load(open(src / 'manifest.json'))
models = []
for tag in ('authored', 'cooked'):
    p = out / f'{stem}_{tag}.glb'
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    models.append({'id': f'{stem}_{tag}', 'label': f'{stem} · normal strength {tag}', 'url': f'{p.name}?v={sha[:12]}',
                   'sha256': sha, 'revision': 'relief-check'})
man['models'] = models
man['default_model'] = models[0]['id']
man['revision'] = 'relief-check'
json.dump(man, open(out / 'manifest.json', 'w'), indent=1)
print('VIEWER', out)
