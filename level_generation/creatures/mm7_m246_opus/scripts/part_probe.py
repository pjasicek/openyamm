"""part_probe.py <glb> [part ...]: what the player sees of a part on every LOD, from front, three-quarter and side: mean texel luma, and how far the shaded normal (normal map in
fs_model.sc's frame) faces an upper-front light. Tells a dark texture from a wrong normal."""
import sys, json, struct, io; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
from transfer_textures import frame, normalize, sample, image, material_maps, floats, source_faces, read_glb
d, B = read_glb(Path(sys.argv[1])); g = np.load(P / 'work/rig.npz'); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); V = (g['v'] * 92.8 / 110) @ C.T; pn = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]; tr = cKDTree(V[g['f']].mean(1)); S = 500
def probe(m, part):
    out = []
    for az in (0, 40, 90):
        a = np.radians(az); v = np.array([np.sin(a), 0, np.cos(a)]); r = np.array([np.cos(a), 0, -np.sin(a)]); L = normalize(v + .7 * r * -1 + np.array([0, 1.1, 0])); zb = np.full((S, S), -1e9); col = np.zeros((S, S)); nl = np.zeros((S, S)); own = np.zeros((S, S), bool)
        for p in m['primitives']:
            at = p['attributes']; X = floats(d, B, at['POSITION']).astype(float); N = floats(d, B, at['NORMAL']); uv = floats(d, B, at['TEXCOORD_0']); I = source_faces(d, B, p); t = X[I]; q = pn[tr.query(t.mean(1))[1]]; mine = np.char.startswith(q.astype(str), part)
            if not mine.any(): continue
            mm = d['materials'][p['material']]; im = material_maps(mm); bc = image(d, B, im['basecolor']); nm = image(d, B, im['normal']); sc = mm['normalTexture'].get('scale', 1.0); k = mine & (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ v > 0); lo = t[mine].reshape(-1, 3); lo, hi = lo.min(0), lo.max(0); ce = (lo + hi) / 2; sz = (hi - lo).max() * 1.05
            for f in np.flatnonzero(k):
                T = t[f]; s = np.c_[(T - ce) @ r, (T - ce)[:, 1]] * S / sz + S / 2; x0, y0 = np.floor(s.min(0)).astype(int).clip(0, S - 1); x1, y1 = np.ceil(s.max(0)).astype(int).clip(0, S - 1); gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); e1, e2 = s[1] - s[0], s[2] - s[0]; ar = e1[0] * e2[1] - e1[1] * e2[0]
                if abs(ar) < 1e-9: continue
                qx, qy = gx + .5 - s[0, 0], gy + .5 - s[0, 1]; b1 = (qx * e2[1] - qy * e2[0]) / ar; b2 = (e1[0] * qy - e1[1] * qx) / ar; i = (b1 >= 0) & (b2 >= 0) & (b1 + b2 <= 1)
                if not i.any(): continue
                b = np.c_[1 - b1[i] - b2[i], b1[i], b2[i]]; z = b @ (T @ v); y, x = gy[i], gx[i]; o = z > zb[y, x]; b, z, y, x = b[o], z[o], y[o], x[o]; zb[y, x] = z; u = b @ uv[I[f]]; n = normalize(b @ N[I[f]]); w = np.ones((len(b), 1)); D = uv[I[f]]; t1, b1_ = frame(w * (T[1] - T[0]), w * (T[2] - T[0]), w * (D[1] - D[0]), w * (D[2] - D[0]), n)
                xy = sample(nm, u)[:, :2] / 127.5 - 1; zz = np.sqrt(np.maximum(1 - (xy ** 2).sum(1), 0)); h = normalize(t1 * xy[:, :1] * sc - b1_ * xy[:, 1:] * sc + n * zz[:, None]); col[y, x] = sample(bc, u) @ [.3, .59, .11]; nl[y, x] = np.maximum(h @ L, 0); own[y, x] = True
        c, l = col[own], nl[own]; out.append(f'{az:3d}: luma {c.mean():5.1f} (dark {np.mean(c < 80):.2f}) light {l.mean():.2f} (unlit {np.mean(l < .1):.2f}) both {np.mean(c * (l + .45)):5.1f}')
    return ' | '.join(out)
if __name__ == '__main__':
    for part in sys.argv[2:] or ['Plume', 'Pauldron', 'Boot']:
        for m in d['meshes']:
            if 'Shadow' not in m['name']: print(f"{part:9s}{m['name']:10s}", probe(m, part))
