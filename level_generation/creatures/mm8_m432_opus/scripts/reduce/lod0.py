"""lod0.py <targets> <mm,degrees,uv mm>: estimate only: how many triangles LOD0 could lose when no surface moves further than the limits in any pose. Exact: head, hair, hands, armholes, shoulders, everything on more than one bone. Hidden faces are free. -> work/lod/LOD0.npz"""
import sys, subprocess, os; sys.argv, A = [sys.argv[0]], sys.argv[1:]; os.environ['BUILT_ONLY'] = '1'; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[2]; src = (P / 'scripts/lods.py').read_text().split('def weights(far):')[0]; exec(src.replace('Path(__file__).resolve()', "Path('%s')" % (P / 'scripts/lods.py')))
G = Glb(SRC); b = []
for p in next(m for m in G.d['meshes'] if m['name'] == NODE)['primitives']: w = G.acc(p['attributes']['WEIGHTS_0']).astype(float); b.append((np.sort(w, 1)[:, -1] < .97)[G.acc(p['indices']).reshape(-1, 3).astype(int)].any(1))
b = np.concatenate(b); free = hidden & ~b; lock = (is_('Skin', 'Eye', 'Moustache', 'Brows', 'Hair', 'Hand', 'Shoulder', 'Collar') | b) & ~free; w = np.where(free, .1, 1.); print('faces', len(b), 'hidden', int(hidden.sum()), 'on more than one bone', int(b.sum()), 'locked', int(lock.sum()))
np.savez(W / 'LOD0_w.npz', w=w, lock=lock, drop=np.zeros(len(b), bool), free=free)
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / 'LOD0.npz'), A[0], '--weights', str(W / 'LOD0_w.npz'), '--guard', A[1]], check=True)
q = np.load(W / 'LOD0.npz'); print({k: len(q[k]) for k in q.files})
