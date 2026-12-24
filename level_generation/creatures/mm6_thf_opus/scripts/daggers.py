"""The accepted daggers out of the installed model: the triangles that hang on the two dagger joints, in the bind pose (Blender axes), with their UVs, each in its own frame
(origin: middle of the grip, x: blade axis towards the tip, y: across the flat). Writes work/daggers.npz. Run with claude_shared/gltf_venv."""
import sys; from pathlib import Path; import numpy as np; from pygltflib import GLTF2
P = Path(__file__).resolve().parents[1]; R_ = P.parents[2]; g = GLTF2().load(str(R_ / 'assets_source/worlds/mm6/models/mm6_thf.glb')); blob = g.binary_blob(); nm = [g.nodes[j].name for j in g.skins[0].joints]; out = {}; mesh = next(m for m in g.meshes if m.name == 'Thief')
def read(i):
    a = g.accessors[i]; b = g.bufferViews[a.bufferView]; t = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4', 5120: 'i1', 5122: '<i2'}[a.componentType]); n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a.type]; x = np.ndarray((a.count, n), t, blob, (b.byteOffset or 0) + (a.byteOffset or 0), (b.byteStride or n * t.itemsize, t.itemsize)).astype(float); return x / np.iinfo(t).max if a.normalized else x
for pr in mesh.primitives:
    a = pr.attributes; X, J, W, U = (read(getattr(a, k)) for k in ('POSITION', 'JOINTS_0', 'WEIGHTS_0', 'TEXCOORD_0')); I = read(pr.indices).reshape(-1, 3).astype(int)
    for s, b in (('R', 'Ybasesword'), ('L', 'Ybasedagger')):
        m = ((J == nm.index(b)) & (W > .5)).any(1); T = I[m[I].all(1)]
        if len(T) < 20: continue
        us = np.unique(T); x = X[us][:, [0, 2, 1]] * [1, -1, 1]; c = x - x.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2]; t = c @ ax[0]; wd = lambda lo, hi: np.ptp((c @ ax[1])[(t >= lo) & (t <= hi)]) if ((t >= lo) & (t <= hi)).any() else 0
        h = np.linspace(t.min(), t.max(), 9); w = [wd(h[i], h[i + 1]) for i in range(8)]; gi = int(np.argmax([np.ptp((c @ ax[1])[np.abs(t - q) < .006]) if (np.abs(t - q) < .006).any() else 0 for q in np.sort(t)])); tg = np.sort(t)[gi]; ax0 = ax[0] if tg < 0 else -ax[0]; t = c @ ax0; tg = -abs(tg); ax1 = ax[1]; ax2 = np.cross(ax0, ax1); grip = (t.min() + tg) / 2; o = x.mean(0) + ax0 * grip; q = (x - o) @ np.stack([ax0, ax1, ax2], 1); q[:, 1] -= np.median(q[:, 1]); q[:, 2] -= np.median(q[:, 2])
        out[s + '_x'] = q; out[s + '_t'] = np.searchsorted(us, T); out[s + '_uv'] = U[us]; print(s, len(T), 'tris', len(us), 'verts, blade from', q.min(0).round(3), 'to', q.max(0).round(3), 'guard at', round(tg - grip, 3))
np.savez(P / 'work/daggers.npz', **out)
