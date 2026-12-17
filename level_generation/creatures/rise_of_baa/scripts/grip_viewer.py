#!/usr/bin/env python3
"""A grip-check review viewer: the shared three.js review page (as rob_review_viewer.py builds it) with one model per
entry, each a body GLB in one tier skin with its held prop merged on its socket joint. For close-ups of the hand that
holds a prop, before and after a fix, from the same page.

    grip_viewer.py <out dir> <title> <id>=<body glb>:<skin or ->:<prop glb>:<joint> [...]

Paths are absolute or relative to the repo. Clips and focuses come from the first body."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rob_review_viewer as rv  # noqa: E402

out = Path(sys.argv[1]).resolve()
title = sys.argv[2]
entries = []
for arg in sys.argv[3:]:
    mid, rest = arg.split('=', 1)
    body, skin, prop, joint = rest.split(':')
    entries.append((mid, rv.REPO / body, skin, rv.REPO / prop, joint))
out.mkdir(parents=True, exist_ok=True)

html = (rv.TEMPLATE / 'index.html').read_text()
html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html)
# the template sits three levels below creatures/; point its vendor import map from wherever this page is
up = '../' * len(out.relative_to(rv.CREATURES).parts)
html = html.replace('"../../../mm6_goblin/', f'"{up}mm6_goblin/')
html = re.sub(r'<h1>.*?</h1><p>.*?</p>', f'<h1>{title}</h1><p>grip check: body and held prop, one model per entry.</p>',
              html)
rv.atomic_write(out / 'index.html', html)
doc, binary = rv.read_glb(entries[0][1])
js = (rv.TEMPLATE / 'review.js').read_text()
js = js.replace("'openyamm:mm6_wwf_texpass_claude:notes'", f"'openyamm:grip:{out.parent.parent.parent.name}:notes'")
js = js.replace('MM6 Werewolf (mm6_wwf) texpass', title)
# a prop merged as skin on a hand joint keeps its bind-pose bounds: three.js would cull it in close-ups of a posed hand
js = js.replace('model=gltf.scene;model.animations', 'model=gltf.scene;model.traverse(o=>{if(o.isMesh)o.frustumCulled=false;});'
                'model.animations')
fx = rv.focuses(doc, binary)
js, n = re.subn(r'const focuses = \{.*?\};', 'const focuses = ' + json.dumps(fx).replace('"', '') + ';', js)
if n != 1:
    raise SystemExit('focuses line not found in the template review.js')
rv.atomic_write(out / 'review.js', js)

models = []
for mid, body, skin, prop, joint in entries:
    glb = out / f'{mid}.glb'
    if skin == '-':  # a model without KHR_materials_variants: as it is
        glb.write_bytes(body.read_bytes())
    else:
        bdoc, bbin = rv.read_glb(body)
        rv.bake_skin(bdoc, bbin, skin, glb)
    rv.attach_prop(glb, prop, joint)
    h = hashlib.sha256(glb.read_bytes()).hexdigest()
    models.append({'id': mid, 'label': f'{mid} · {Path(body).name} + {Path(prop).name} on {joint}',
                   'url': f'{glb.name}?v={h[:12]}', 'sha256': h, 'revision': 'grip-check'})
    print('VIEWER', glb, h[:12])
durations = {}
for anim in doc['animations']:
    durations[anim['name']] = round(max(float(doc['accessors'][s['input']]['max'][0]) for s in anim['samplers']), 6)
clips = {name: {'label': name, 'duration': d, 'mode': 'loop' if name in rv.LOOPS else 'once',
                'provenance': 'grip check', 'anchors': []} for name, d in durations.items()}
manifest = {'revision': 'grip-check', 'creature': title, 'default_model': models[0]['id'],
            'default_clip': 'Standing' if 'Standing' in clips else next(iter(clips)), 'models': models,
            'clips': clips, 'issues': [], 'feedback': 'feedback/user_feedback.json', 'model': models[0]['url'],
            'model_sha256': models[0]['sha256']}
rv.atomic_write(out / 'manifest.json', json.dumps(manifest, indent=1) + '\n')
(out / 'feedback').mkdir(exist_ok=True)
fb = out / 'feedback/user_feedback.json'
if not fb.exists():
    fb.write_text(json.dumps({'findings': []}) + '\n')
print('MANIFEST', out / 'manifest.json', len(models), 'models', len(clips), 'clips')
