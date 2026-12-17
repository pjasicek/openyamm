"""A review-only viewer for grip close-ups: a copy of a project's review viewer page with one model, a viewer GLB in
which the free arm (default 'Bip01 R Clavicle', her left: MM9's raw R) is scaled to 1 % in every clip, so close-up
cameras round the wand/staff hand are not blocked when the casts cross the hands (Witch v5 cast: the palm camera sat
inside the other forearm). Label the sheets "free arm hidden". Frustum culling is off on this page (three.js culls skinned
meshes by their bind-pose bounds, which hid the wand of a raised hand).
Usage (out dir at the same depth as the source, e.g. review/viewer_grip: the page imports three.js by a relative path): gripcheck_viewer.py <source viewer dir> <viewer glb> <out dir> <model id> [--hide 'Bip01 R Clavicle']"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

argv = sys.argv[1:]
hide = 'Bip01 R Clavicle'
if '--hide' in argv:
    k = argv.index('--hide'); hide = argv[k + 1]; del argv[k:k + 2]
src, glb, out, mid = Path(argv[0]), Path(argv[1]), Path(argv[2]), argv[3]
out.mkdir(parents=True, exist_ok=True)
shutil.copy(src / 'index.html', out / 'index.html')
# three.js culls a skinned mesh by its bind-pose bounds: the wand/staff primitive vanished from close-ups of a raised
# hand (its bind pose is at the hip). The grip page draws everything.
js = (src / 'review.js').read_text()
key = 'model=gltf.scene;'
assert key in js
js = js.replace(key, key + 'model.traverse(o=>{o.frustumCulled=false;});', 1)
(out / 'review.js').write_text(js)
(out / 'feedback').mkdir(exist_ok=True)
(out / 'feedback' / 'user_feedback.json').write_text('{"findings": []}\n')
g = Glb(glb); doc = g.json
names = [n.get('name') for n in doc['nodes']]
node = names.index(hide)
for anim in doc['animations']:
    T = max(float(g.accessor(s['input']).max()) for s in anim['samplers'])
    anim['channels'] = [c for c in anim['channels'] if not (c['target']['node'] == node and c['target']['path'] == 'scale')]
    anim['samplers'].append({'input': g.append_accessor(np.array([[0.0], [T]]), 'SCALAR'),
                             'output': g.append_accessor(np.full((2, 3), 0.01), 'VEC3'), 'interpolation': 'LINEAR'})
    anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': node, 'path': 'scale'}})
dst = out / f'{mid}.glb'
g.write(dst)
sha = hashlib.sha256(dst.read_bytes()).hexdigest()
man = json.loads((src / 'manifest.json').read_text())
man['models'] = [{'id': mid, 'label': f'{mid} (grip check: {hide} hidden)', 'url': f'{mid}.glb?v={sha[:12]}',
                  'sha256': sha, 'revision': 'grip'}]
man['default_model'] = mid; man['model'] = f'{mid}.glb?v={sha[:12]}'; man['model_sha256'] = sha
(out / 'manifest.json').write_text(json.dumps(man, indent=1))
print('GRIPVIEWER', out, mid, 'hidden', hide)
