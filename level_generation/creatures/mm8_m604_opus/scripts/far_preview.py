"""far_preview.py: a quick look at LOD1 to LOD3, no game file: export/mm8_m604.glb collapsed by qem.py on the same UVs and textures -> work/lod/far_<n>.glb. The real far levels come after acceptance."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); from glblib import Glb; W = P / 'work/lod'; W.mkdir(exist_ok=True); SRC = P / 'export/mm8_m604.glb'
a = Glb(SRC); M = next(m for m in a.d['meshes'] if m['name'] == 'EtherKnight'); J = [a.d['nodes'][j]['name'] for j in a.d['skins'][0]['joints']]; w = []
for i, p in enumerate(M['primitives']):
    F = a.acc(p['indices']).ravel().reshape(-1, 3).astype(int); jt = a.acc(p['attributes']['JOINTS_0']).astype(int); wt = a.acc(p['attributes']['WEIGHTS_0']).astype(float); x = a.acc(p['attributes']['POSITION']).astype(float)[F].mean(1); hj = [k for k, n in enumerate(J) if '_Hand' in n or 'Finger' in n]
    hand = (np.isin(jt, hj) * wt).sum(1)[F].mean(1) > .5; q = np.ones(len(F)); q[hand] = 4; q = np.full(len(F), 5.) if i == 1 else q; w.append(q)
w = np.concatenate(w); z = np.zeros(len(w), bool); print('faces', len(w)); np.savez(W / 'w.npz', w=w, lock=z, drop=z, free=z); job = []
for n, t, fl in ((1, 5200, []), (2, 2400, ['--nouv', '--flip', '.2', '--wuv', '.02', '--wn', '.01']), (3, 1250, ['--nouv', '--flip', '.1', '--wuv', '.01', '--wn', '.004'])): job.append((n, t, subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), 'EtherKnight', str(W / f'far{n}.npz'), str(t), '--weights', str(W / 'w.npz'), *fl])))
for n, t, j in job:
    assert not j.wait(); q = np.load(W / f'far{n}.npz'); T = q[next(k for k in q.files if k.startswith('tris_'))]; raw = SRC.read_bytes(); L = int.from_bytes(raw[12:16], 'little'); d = json.loads(raw[20:20 + L]); b = bytearray(raw[28 + L:]); m = next(m for m in d['meshes'] if m['name'] == 'EtherKnight')
    for i, p in enumerate(m['primitives']):
        F = T[T[:, 0] == i][:, 1:4].astype('<u4'); b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=F.nbytes)); b.extend(F.tobytes()); d['accessors'].append(dict(bufferView=len(d['bufferViews']) - 1, componentType=5125, count=F.size, type='SCALAR')); p['indices'] = len(d['accessors']) - 1
    d['buffers'][0]['byteLength'] = len(b); e = json.dumps(d, separators=(',', ':')).encode(); e += b' ' * (-len(e) % 4); b += b'\0' * (-len(b) % 4); (W / f'far_{n}.glb').write_bytes(b'glTF' + (2).to_bytes(4, 'little') + (28 + len(e) + len(b)).to_bytes(4, 'little') + len(e).to_bytes(4, 'little') + b'JSON' + e + len(b).to_bytes(4, 'little') + b'BIN\0' + bytes(b)); print('LOD', n, 'triangles', len(T))
