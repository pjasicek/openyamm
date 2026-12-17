#!/usr/bin/env python3
"""Grip audit review viewer for one audit_list.tsv row: the shared three.js review page with the body (as exported,
no tier bake) and its held prop merged as skin on the attach node, as the engine attaches it. A node that is not a
skin joint (Xbase, Club, Staff ...) is first appended to the skin's joints (inverse bind = its rest world inverse),
so its own animation channels still move the prop. Rows whose prop is skinned in the body (handle:...) get the body
alone.

    grip_audit_viewer.py <tag> [<out dir>]     (default grip_audit/viewers/<tag>; rows from audit_list.tsv, then
                                               grip_audit/fixes/fix_list.tsv: fix candidates)"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
import rob_review_viewer as rv  # noqa: E402
from glb_pose import Glb, Model  # noqa: E402

AUDIT = HERE.parent / 'grip_audit'
tag = sys.argv[1]
row = next(r.split('\t') for lst in ('audit_list.tsv', 'fixes/fix_list.tsv') if (AUDIT / lst).exists()
           for r in (AUDIT / lst).read_text().splitlines() if r and not r.startswith('#') and r.split('\t')[0] == tag)
_, status, family, prop_label, side, body, prop, node = row
out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else AUDIT / 'viewers' / tag
out.mkdir(parents=True, exist_ok=True)
body_path = rv.REPO / body


def ensure_joint(glb_path, node_name):
    """Append a non-joint node to the skin's joints (inverse bind = inverse of its rest world matrix)."""
    doc, raw = rv.read_glb(glb_path)
    names = [n.get('name') for n in doc['nodes']]
    skin = doc['skins'][0]
    ni = names.index(node_name)
    if ni in skin['joints']:
        return
    m = Model(Glb(glb_path))
    W = m.world({})
    ibm = rv.read_accessor(doc, bytes(raw), skin['inverseBindMatrices']).reshape(-1, 16)
    new = np.linalg.inv(W[ni]).T.reshape(1, 16)  # column-major
    binary = bytearray(raw)
    skin['joints'].append(ni)
    skin['inverseBindMatrices'] = rv.add_accessor(doc, binary, np.vstack([ibm, new]).astype(np.float32), 5126,
                                                  'MAT4', None)
    doc['bufferViews'][-1].pop('target', None)  # inverse binds are not vertex data
    doc['buffers'][0]['byteLength'] = len(binary)
    tmp = Path(glb_path).with_name(f'.{Path(glb_path).name}.tmp{os.getpid()}')
    rv.write_glb(tmp, doc, bytes(binary))
    os.replace(tmp, glb_path)
    print('JOINT appended', node_name)


html = (rv.TEMPLATE / 'index.html').read_text()
title = f'grip audit {tag}: {family}, {prop_label}'
html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html)
up = '../' * len(out.relative_to(rv.CREATURES).parts)
html = html.replace('"../../../mm6_goblin/', f'"{up}mm6_goblin/')
html = re.sub(r'<h1>.*?</h1><p>.*?</p>', f'<h1>{title}</h1><p>grip audit: body and held prop as attached.</p>', html)
rv.atomic_write(out / 'index.html', html)
doc, binary = rv.read_glb(body_path)
js = (rv.TEMPLATE / 'review.js').read_text()
js = js.replace("'openyamm:mm6_wwf_texpass_claude:notes'", f"'openyamm:gripaudit:{tag}:notes'")
js = js.replace('MM6 Werewolf (mm6_wwf) texpass', title)
js = js.replace('model=gltf.scene;model.animations', 'model=gltf.scene;model.traverse(o=>{if(o.isMesh)o.frustumCulled=false;});'
                'model.animations')
fx = rv.focuses(doc, binary)
js, n = re.subn(r'const focuses = \{.*?\};', 'const focuses = ' + json.dumps(fx).replace('"', '') + ';', js)
if n != 1:
    raise SystemExit('focuses line not found in the template review.js')
rv.atomic_write(out / 'review.js', js)

glb = out / f'{tag}.glb'
glb.write_bytes(body_path.read_bytes())
if not prop.startswith('handle:'):
    ensure_joint(glb, node)
    rv.attach_prop(glb, rv.REPO / prop, node)
h = hashlib.sha256(glb.read_bytes()).hexdigest()
models = [{'id': tag, 'label': f'{tag} · {Path(body).name} + {Path(prop).name} on {node}', 'url': f'{glb.name}?v={h[:12]}',
           'sha256': h, 'revision': 'grip-audit'}]
durations = {a['name']: round(max(float(doc['accessors'][s['input']]['max'][0]) for s in a['samplers']), 6)
             for a in doc['animations']}
clips = {k: {'label': k, 'duration': d, 'mode': 'loop' if k in rv.LOOPS else 'once', 'provenance': 'grip audit',
             'anchors': []} for k, d in durations.items()}
manifest = {'revision': 'grip-audit', 'creature': title, 'default_model': tag,
            'default_clip': 'Standing' if 'Standing' in clips else next(iter(clips)), 'models': models, 'clips': clips,
            'issues': [], 'feedback': 'feedback/user_feedback.json', 'model': models[0]['url'],
            'model_sha256': h}
rv.atomic_write(out / 'manifest.json', json.dumps(manifest, indent=1) + '\n')
(out / 'feedback').mkdir(exist_ok=True)
fb = out / 'feedback/user_feedback.json'
if not fb.exists():
    fb.write_text(json.dumps({'findings': []}) + '\n')
print('VIEWER', glb, h[:12], len(clips), 'clips')
