"""LOD meshes of a GLB in rest pose, one row per LOD, clay by part (rig triangle nearest to each): farview.py <glb> <out.png> [zoom=1]; no Blender."""
import colorsys, json, struct, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; import fast
P = Path(__file__).resolve().parents[1]; b = open(sys.argv[1], 'rb').read(); d = json.loads(b[20:20 + struct.unpack_from('<I', b, 12)[0]]); L = [0] + d['meshes'][0]['extras']['openyamm_lods']; g = np.load(P / 'work/rig.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T = cKDTree(g['v'][g['f']].mean(1)); prt = g['part'][g['f'][:, 0]]; pal = np.array([colorsys.hsv_to_rgb((i * .381966) % 1, .5, .55) for i in range(200)]); rows = []
print('meshes', L, [sum(d['accessors'][p['indices']]['count'] // 3 for p in d['meshes'][m]['primitives']) for m in L])
for m in L[int(sys.argv[3]) if len(sys.argv) > 3 else 0:]:
    v, f = fast.glb(sys.argv[1], m); v = v @ C; c = pal[prt[T.query(v[f].mean(1))[1]]]; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; F = np.arange(len(f) * 3).reshape(-1, 3); vv = v[f].reshape(-1, 3); N = np.repeat(n, 3, 0)
    rows.append([fast.draw(vv, F, c, az, el, at, s, res=640, N=N) for az, el, at, s in ((0, 4, (0, 0, .92), 1.9), (180, 4, (0, 0, .92), 1.9), (0, 0, (0, 0, 1.4), .75), (45, 5, (0, 0, 1.4), .75), (150, 5, (0, 0, 1.4), .75))])
fast.save(rows, sys.argv[2])
