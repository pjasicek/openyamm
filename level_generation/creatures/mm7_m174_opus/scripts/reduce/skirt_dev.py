"""skirt_dev.py <glb> <lods.npz dir> ...: how far LOD0's skirt points stand from the LOD1 skirt, walk and run, every second frame, by side of the body (mm, mean of the frames' 95th percentile and the worst): cloth that caves in on the lighter level"""
import sys, numpy as np; from pathlib import Path; H = Path(__file__).resolve(); P = H.parents[2]; sys.path.insert(0, str(H.parent)); from glblib import Glb; import fit; from scipy.spatial import cKDTree
g = Glb(P / 'work/reduce/lod0_src.glb'); m = g.d['meshes'][0]['primitives'][0]; a = m['attributes']; X = g.acc(a['POSITION']).astype(float); F = g.acc(m['indices']).reshape(-1, 3).astype(int); q = np.load(P / 'work/frozen/geo_Body.npz'); PN = [str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']]; sk = q['part'] == PN.index('Skirt'); Vs = np.unique(F[sk]); R = X[Vs]; ang = np.degrees(np.arctan2(R[:, 0], R[:, 2])); reg = {'front': np.abs(ang) < 45, 'left': (ang >= 45) & (ang < 135), 'right': (ang <= -45) & (ang > -135), 'back': np.abs(ang) >= 135}
def pose(S):
    Y = np.zeros_like(X)
    for k in '01':
        if f'JOINTS_{k}' in a: J = g.acc(a[f'JOINTS_{k}']).astype(int); W = g.acc(a[f'WEIGHTS_{k}']).astype(float); Y += np.einsum('vk,vkab,vb->va', W, S[J][:, :, :3], np.c_[X, np.ones(len(X))])
    return Y
for d in sys.argv[1:]:
    z = np.load(Path(d) / 'LOD1.npz'); T = z[z.files[0]]; T = T[(T[:, 0] == 0) & (T[:, 4] < len(F))]; T = T[sk[T[:, 4]]][:, 1:4]; o = {k: [] for k in reg}
    for clip, n in (('Walking', 28), ('Running', 19)):
        for f in range(0, n, 2):
            Y = pose(g.pose(g.frame(clip, f / 30))[0]); t = Y[T]; s = np.concatenate([(t * np.array(b)[None, :, None]).sum(1) for b in ((1/3,) * 3, (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (1, 0, 0), (0, 1, 0), (0, 0, 1))]); i = cKDTree(s).query(Y[Vs], k=40)[1] % len(T); B, e = fit.closest(Y[Vs], t[i][:, :, 0], t[i][:, :, 1], t[i][:, :, 2]); e = e.min(1) * 1000; [o[k].append((np.percentile(e[r], 95), e[r].max())) for k, r in reg.items()]
    print(Path(d).name, len(T), 'triangles;', '; '.join('%s %.0f / %.0f' % (k, np.mean([x[0] for x in v]), max(x[1] for x in v)) for k, v in o.items()))
