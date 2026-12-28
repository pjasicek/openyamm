"""What the last round changed in the motion: every bone, every frame, this state against work/tmp/before_panel3 (degrees, mm); triangles of both exports; aim and nock."""
import sys, json, struct; from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; NM = [str(x) for x in np.load(P / 'work/final.npz', allow_pickle=True)['names']]
for c in ('Standing', 'Walk', 'Run', 'Attack', 'Hit', 'Death', 'Dead', 'Fidget'):
    a, b = np.load(P / f'work/tmp/before_panel3/fin_{c}.npz'), np.load(P / f'work/fin_{c}.npz'); d = np.degrees(Ro.from_matrix((np.swapaxes(a['R'], 2, 3) @ b['R']).reshape(-1, 3, 3)).magnitude()).reshape(a['R'].shape[:2]); m = np.linalg.norm(a['p'] - b['p'], axis=2) * 1000
    o = [(NM[j], round(float(d[:, j].max()), 1), round(float(m[:, j].max()), 1), 'f%d..%d' % tuple(np.nonzero((d[:, j] > .5) | (m[:, j] > .5))[0][[0, -1]])) for j in range(len(NM)) if (d[:, j].max() > .5 or m[:, j].max() > .5) and not NM[j].startswith('Skirt')]
    print(c, 'skirt up to', round(float(max(d[:, j].max() for j in range(len(NM)) if NM[j].startswith('Skirt')))), 'deg; other bones that changed:', o or 'none')
for g in (P / 'work/tmp/before_panel3/mm8_m628.glb', P / 'export/mm8_m628.glb'):
    b = g.read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); print(g.name, 'triangles', [(m.get('name'), sum(j['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])) for m in j['meshes']], 'clips', [(a['name']) for a in j['animations']])
