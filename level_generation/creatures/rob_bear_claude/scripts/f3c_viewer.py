"""Show both builds and their actual reduced colour meshes in review/viewer_f3c."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared/floor'))
from glb_pose import Glb

base = project / 'review/viewer'
dest = project / 'review/viewer_f3c'
(dest / 'feedback').mkdir(parents=True, exist_ok=True)
for name in ['index.html', 'review.js', 'feedback/user_feedback.json']:
    shutil.copy(base / name, dest / name)
manifest = json.loads((base / 'manifest.json').read_text())
manifest.update(models=[], default_model='f3c', revision='f3c')
for label, model in [('f3b', project / 'work/f3c/rob_bear_before_f3c.glb'), ('f3c', project / 'export/rob_bear.glb')]:
    for level in range(4):
        tag = label if not level else f'{label}_l{level}'
        path = dest / f'{tag}.glb'
        if not level:
            shutil.copy(model, path)
        else:
            glb = Glb(model)
            mesh = glb.json['meshes'][0]['extras']['openyamm_lods'][level - 1]
            assert glb.json['meshes'][mesh]['name'] == f'Bear_LOD{level}'
            next(n for n in glb.json['nodes'] if n.get('mesh') == 0)['mesh'] = mesh
            glb.write(path)
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest['models'].append(dict(id=tag, label=tag, url=path.name + '?v=' + sha[:12], revision='f3c', sha256=sha))
(dest / 'manifest.json').write_text(json.dumps(manifest, indent=1) + '\n')

