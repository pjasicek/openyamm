#!/usr/bin/env python3
"""Lane L9: shared-gates config (claude_shared/gates) for an R family from its base GLB: the troll's gates.json as the
template (posture limits), bones mapped from the canonical B_* names to the base's joints (B_* itself, or 3ds Max
'Bip01 L UpperArm' style), clips filtered to the ones the base has (rest Standing/Fidget, walk Walking/Walk2,
run Running/Run/Jog, attack Attack*). Optional props: <node>=<glb> pairs (rigid prop on that joint).
Usage: l9_gates_json.py <project dir> <base glb> [<node>=<glb> ...]   writes <project>/gates.json"""
import json
import struct
import sys
from pathlib import Path

proj, glb = Path(sys.argv[1]), Path(sys.argv[2])
props = [a.split('=', 1) for a in sys.argv[3:]]
data = glb.read_bytes()
n = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20 + n])
names = [nd.get('name', '') for nd in doc['nodes']]
joints = {names[j] for s in doc.get('skins', []) for j in s['joints']}
clips = [a['name'] for a in doc.get('animations', [])]
tpl = json.load(open(Path(__file__).resolve().parents[2] / 'rob_troll_claude' / 'gates.json'))
bones = {}
for key in tpl['bones']:
    side = key[2] if key[2:4] in ('L_', 'R_') else ''
    part = key[4:] if side else key[2:]
    cands = [key, f'Bip01 {side} {part}' if side else f'Bip01 {part}', f'Bip02 {side} {part}' if side else f'Bip02 {part}']
    if side:
        cands += [f'{part}_{side[0]}', f'{part.replace("Forearm", "ForeArm")}_{side[0]}']
    else:
        cands += [part]
    if part == 'Toe0':
        cands += [f'Bip01 {side} Toe0', f'Bip02 {side} Toe0']
    hit = next((c for c in cands if c in joints), None)
    if hit:
        bones[key] = hit
missing = [k for k in tpl['bones'] if k not in bones]
want = {'rest': ['Standing', 'Fidget'], 'walk': ['Walking', 'Walk2', 'Walk'], 'run': ['Running', 'Run', 'Jog'],
        'attack': [c for c in clips if c.lower().startswith('attack')]}
cfg = dict(tpl)
cfg['bones'] = bones
cfg['clips'] = {k: [c for c in v if c in clips] for k, v in want.items() if any(c in clips for c in v)}
cfg['props'] = []                                   # held props: as the base binding, gated with the base
json.dump(cfg, open(proj / 'gates.json', 'w'), indent=1)
print('gates.json', proj.name, 'bones', len(bones), 'missing', missing, 'clips', cfg['clips'])
