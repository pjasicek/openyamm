"""HH Lightning Turret B (H-81/H-82 stand-in): the C2 corrupted sentinel (hh_derelict_claude export, pale Ancient alloy,
cold blue light, chitin and flesh grafts) as export/hh_lightning_turret.glb with
- variants renamed lt_b (bound; kc_apply.py sets its ramps and white-blue glow) and lt_dark (unbound spare);
- a `Charge` clip: the Attack's first pose held for HOLD seconds, then the Attack (shot at HOLD + 0.1667 s). The engine
  grows the charge glow at the bound glow sockets from the clip's start to its impact: the 1 s warning (D10).
Run after any re-export of hh_sentinel_corrupt.glb, then kc_apply.py build/install hh_lightning_turret.glb."""
import json
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import accessor_bytes, append_accessor, read_glb, write_glb

HOLD = 0.85
source = REPO / 'level_generation/creatures/hh_derelict_claude/export/hh_sentinel_corrupt.glb'
doc, payload = read_glb(source)
payload = bytearray(payload)
doc['extensions']['KHR_materials_variants']['variants'] = [{'name': 'lt_b'}, {'name': 'lt_dark'}]
attack = next(a for a in doc['animations'] if a['name'] == 'Attack')
samplers = []
for sampler in attack['samplers']:
    times = np.frombuffer(accessor_bytes(doc, payload, sampler['input']), '<f4')
    accessor = doc['accessors'][sampler['output']]
    width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[accessor['type']]
    values = np.frombuffer(accessor_bytes(doc, payload, sampler['output']), '<f4').reshape(len(times), -1)
    if sampler.get('interpolation') == 'CUBICSPLINE':
        raise ValueError('cubic sampler')
    new_t = np.concatenate(([0.0], times + HOLD)).astype('<f4')
    new_v = np.concatenate((values[:1], values)).astype('<f4')
    t_acc = dict(doc['accessors'][sampler['input']])
    t_acc.update(min=[float(new_t.min())], max=[float(new_t.max())])
    v_acc = dict(accessor)
    v_acc.pop('min', None), v_acc.pop('max', None)
    samplers.append({'input': append_accessor(doc, payload, t_acc, new_t.tobytes()),
                     'output': append_accessor(doc, payload, v_acc, new_v.tobytes()),
                     'interpolation': sampler.get('interpolation', 'LINEAR')})
doc['animations'] = [a for a in doc['animations'] if a['name'] != 'Charge']
doc['animations'].append({'name': 'Charge', 'channels': [dict(c) for c in attack['channels']], 'samplers': samplers})
target = PROJECT / 'export/hh_lightning_turret.glb'
write_glb(target, doc, payload)
print('wrote', target, 'Charge length', HOLD + max(doc['accessors'][s['input']]['max'][0] for s in attack['samplers']))
