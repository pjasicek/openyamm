"""Base LOD0 facts: connected components (welded by position), their dominant joints, bbox and UV range; head-set faces
(UV in the head half of the 2080x1024 atlas); rest positions of key joints. Usage: inspect_mesh.py <glb>"""
import sys
import numpy as np
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from glb_pose import Glb, Model
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
g = Glb(sys.argv[1]); m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
pr = m.primitives[0]
P, T = pr['positions'], pr['triangles']
uv = g.accessor(g.json['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']).astype(float)
print('verts', len(P), 'tris', len(T), 'bbox', P.min(0).round(3), P.max(0).round(3))
print('uv range', uv.min(0).round(3), uv.max(0).round(3))
key = np.round(P / 1e-5).astype(np.int64)
_, weld = np.unique(key, axis=0, return_inverse=True); weld = weld.ravel()
e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]]); e = weld[e]
n = weld.max() + 1
ncomp, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
vlab = lab[weld]
jn = [names[j] for j in m.joints]
dom = np.array([jn[pr['joints'][v][np.argmax(pr['weights'][v])]] for v in range(len(P))])
print('components', ncomp)
for c in range(ncomp):
    vs = np.where(vlab == c)[0]
    ft = np.where(vlab[T[:, 0]] == c)[0]
    u, cnt = np.unique(dom[vs], return_counts=True)
    top = sorted(zip(cnt, u))[::-1][:3]
    print(c, 'v', len(vs), 't', len(ft), 'bbox', P[vs].min(0).round(3), P[vs].max(0).round(3), 'uv', uv[vs].min(0).round(3),
          uv[vs].max(0).round(3), top)
head = uv[T].mean(1)[:, 0] > 0.5
print('faces with uv.x>0.5 (head set):', int(head.sum()))
hv = np.unique(T[head])
print('head verts bbox', P[hv].min(0).round(3), P[hv].max(0).round(3), 'min y', P[hv][:, 1].min().round(3))
w = m.world({})
for nm in ['B_Pelvis', 'B_Head', 'B_Neck', 'B_L_UpperArm', 'B_L_Forearm', 'B_L_Hand', 'B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand',
           'B_L_Calf', 'B_L_Foot', 'B_L_Toe0', 'B_R_Foot', 'Sword', 'B_L_Finger1', 'B_R_Finger1']:
    i = names.index(nm)
    print(nm, 'pos', w[i][:3, 3].round(4), 'yaxis', w[i][:3, 1].round(3))
