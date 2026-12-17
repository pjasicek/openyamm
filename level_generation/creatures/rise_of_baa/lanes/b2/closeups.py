"""Lane B2: full-size close-up shots of named parts (the orchestrator's owed checks: roc wing and tail feathers, both
sides; the hydra's five heads, crests and spikes, both sides). The review viewer's camera only knows six focus names,
so this patches the candidate viewer's review.js (review/viewer, built by t2r_viewer.py) with focuses on the parts'
bind-pose centres (LOD0 POSITION of vertices weighted mostly to the named bones, plus an optional lift, e.g. the roc's
Fly root offset), takes the shots through tools/run_creature_review.py (the four focus names arms, shoulders, skirt,
feet are reused for the parts, in order). The optional above and below views use the quarter/rear slots to show
both faces of flight feathers. Restore the original viewer after the shots.
Usage: closeups.py <family> <clip> <lift y> <part=bone+bone:distance> [... up to 4] -- <view> [...]"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path('/home/pjasicek/github/OpenYAMM')
CREATURES = REPO / 'level_generation/creatures'
args = sys.argv[1:]
family, clip, lift = args[0], args[1], float(args[2])
sep = args.index('--')
parts, views = args[3:sep], args[sep + 1:]
P = CREATURES / f'rob_{family}_claude'
raw = (P / 'export' / f'rob_{family}.glb').read_bytes()
n = struct.unpack_from('<I', raw, 12)[0]
doc = json.loads(raw[20:20 + n])
binary = raw[20 + n + 8:]
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
COMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def acc(i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    k = COMP[a['type']]
    arr = np.frombuffer(binary, TYPES[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0))
    return arr.reshape(a['count'], k)


skin = doc['skins'][0]
joint_names = [doc['nodes'][j].get('name', '') for j in skin['joints']]
prims = doc['meshes'][0]['primitives']
pos = np.concatenate([acc(p['attributes']['POSITION']) for p in prims])
jnt = np.concatenate([acc(p['attributes']['JOINTS_0']) for p in prims])
wgt = np.concatenate([acc(p['attributes']['WEIGHTS_0']).astype(np.float64) for p in prims])
dom = jnt[np.arange(len(jnt)), np.argmax(wgt, 1)]
slots = ['arms', 'shoulders', 'skirt', 'feet']
foc = {}
names = []
for slot, spec in zip(slots, parts):
    name, rest = spec.split('=', 1)
    bones, dist = rest.split(':')
    ok = np.array([any(b in jn for b in bones.split('+')) for jn in joint_names])
    pts = pos[ok[dom]]
    c = (pts.min(0) + pts.max(0)) / 2
    foc[slot] = [round(float(c[0]), 4), round(float(c[1] + lift), 4), round(float(c[2]), 4), float(dist)]
    names.append((slot, name))
    print(name, slot, foc[slot], len(pts), 'verts')
js = P / 'review' / 'viewer' / 'review.js'
text = js.read_text()
m = re.search(r'const focuses = (\{.*?\});', text)
cur = json.loads(re.sub(r'(\w+):', r'"\1":', m.group(1)))
cur.update(foc)
patched = text.replace(m.group(0), 'const focuses = ' + json.dumps(cur) + ';')
aliases = {}
for angle, slot, direction in [('above', 'quarter', '0,1,-0.25'), ('below', 'rear', '0,-1,-0.25')]:
    if angle in views:
        assert slot not in views
        aliases[angle] = slot
        patched, n = re.subn(slot + r':\[[^]]+\]', f'{slot}:[{direction}]', patched)
        assert n == 1
token = (P / 'work' / 'lease_t2r.txt').read_text().strip()
try:
    js.write_text(patched)
    for t in 'abc':
        specs = [f'{family}_{t}_closeup_{name}_{v}:{clip}:0:{aliases.get(v, v)}:{slot}'
                 for slot, name in names for v in views]
        subprocess.run(['python3', str(REPO / 'tools/run_creature_review.py'), '--project', str(P), '--token', token,
                        '--tier', f'rob_{family}_{t}_candidate', 'shots', *specs], check=True)
finally:
    js.write_text(text)
print('DONE', len(names) * len(views) * 3, 'shots in', P / 'review' / 'shots')
