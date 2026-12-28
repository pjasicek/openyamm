"""Paint, step 1: work/c/M440.npz + Club.npz -> work/t/base.npz: welded vertices, faces, corner normals, part and material per face, how much each face is ever seen (poses x cameras). The UVs are made from this."""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'claude')); sys.argv = sys.argv[:1]
from posed import *
from base import WD
Bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
SIDE = lambda y: np.interp(y, [800, 950, 1150, 1300], [0, 0, 20, 60])           # depth of the line down his flank: behind it the back
def main():
    d = dict(np.load(P / 'work/c/M440.npz')); f = d['f']; p = d['parts'].astype(str)[f[:, 0]]; mat = d['mat'].astype(str); c = d['vb'][f].mean(1); sd = np.where(c[:, 0] > 0, '.L', '.R'); part = p.astype('U20')
    tz = c[:, 2]; ty = c[:, 1]; bar = p == 'Barrel'; part[bar] = np.where(ty[bar] < 800, 'Hips', np.where(tz[bar] < SIDE(ty[bar]), 'Back', np.where(ty[bar] < 1000, 'Belly', 'Breast')))
    for s in 'LR':
        for a, b in ((f'Arm{s}', f'Arm.{s}'), (f'Leg{s}', f'Leg.{s}'), (f'Foot{s}', f'Foot.{s}'), (f'Toes{s}', f'Foot.{s}'), (f'Palm{s}', f'Hand.{s}'), (f'Nails{s}', f'Nails.{s}')): part[p == a] = b
        part[np.char.startswith(p, f'Digit{s}')] = f'Hand.{s}'
    for a, b in (('Eyes', 'Eye'), ('Tusk', 'Tusk'), ('Horn', 'Horn'), ('Horn base', 'Horn base'), ('Shin pelt', 'Shin pelt'), ('Shin cord', 'Shin cord'), ('Shin bone', 'Shin bone'), ('Bicep pelt', 'Bicep pelt'), ('Bicep cord', 'Bicep cord'), ('Bicep bone', 'Bicep bone'), ('Wrap', 'Wrap'), ('Wrap cord', 'Wrap cord'), ('Greave', 'Greave'), ('Cuff', 'Cuff')): k = p == a; part[k] = np.char.add(b, sd[k])
    k = p == 'Plate stud'; part[k] = np.char.add(np.where(c[k, 1] > 600, 'Cuff stud', 'Greave stud'), sd[k])
    n = np.cross(d['vb'][f[:, 1]] - d['vb'][f[:, 0]], d['vb'][f[:, 2]] - d['vb'][f[:, 0]])
    for a in ('Skirt', 'Rag'):                                          # two faces of one sheet: the inner one gets its own name
        k = np.nonzero(p == a)[0]; F = {'Skirt': 'Skirt in', 'Rag': 'Rag in'}[a]; q = c[k]; out = (n[k][:, [0, 2]] * q[:, [0, 2]]).sum(1) if a == 'Skirt' else n[k][:, 2]; part[k[out < 0]] = F
    # seen: poses x cameras, face number buffer
    seen = np.zeros(len(f)); area = np.linalg.norm(n, axis=1) / 2
    for role, i in (('Standing', 0), ('Walking', 10), ('Walking', 38), ('Running', 20), ('Attack', 30), ('Attack', 48), ('Attack', 64), ('Hit', 16), ('Death', 50), ('Death', 86)):
        v = pose(d, role, i); o = v.mean(0)
        for el in (-12, 8, 35):
            for az in range(0, 360, 30):
                b = ids(v, f, az, el, o, 2300, 900); seen += np.bincount(b[b >= 0], minlength=len(f)) * (2300 / 900) ** 2
    seen = seen / np.maximum(area, 1); print('faces never seen', int((seen < .02).sum()), 'of', len(f), 'their share of the surface %.2f' % (area[seen < .02].sum() / area.sum()))
    ce = dict(np.load(P / 'work/c/Club.npz')); cv = ce['v']; cf = ce['f']; cn = ce['n']
    V = np.vstack([Bl(d['vb'] / 1000), Bl(cv[:, [0, 2, 1]] * [1, 1, -1])]); n0 = len(d['vb']); F = np.vstack([f, cf + n0]); Nn = np.vstack([Bl(d['n']), Bl(cn[:, [0, 2, 1]] * [1, 1, -1])])     # the club stands upright, head up
    part = np.r_[part, np.where(cv[cf].mean(1)[:, 2] > .44, 'Club head', 'Club handle')]; mat = np.r_[mat, ce['mat'].astype(str)]; seen = np.r_[seen, np.ones(len(cf))]; atlas = np.where(np.isin(np.char.partition(part.astype(str), '.')[:, 0], ['Face', 'Eye', 'Tusk']), 'Head', np.where(np.char.startswith(part.astype(str), 'Club'), 'Club', np.where(np.isin(np.char.partition(part.astype(str), '.')[:, 0], ['Breast', 'Belly', 'Back', 'Hips', 'Nape', 'Arm', 'Hand', 'Leg', 'Foot', 'Nails']), 'Skin', 'Gear')))
    piece = np.r_[np.zeros(n0, int), np.ones(len(cv), int)]; key = np.c_[np.round(V * 2e4), piece]; _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); Fw = inv[F]; bad = (Fw[:, 0] == Fw[:, 1]) | (Fw[:, 1] == Fw[:, 2]) | (Fw[:, 0] == Fw[:, 2]); print('collapsed by the weld', int(bad.sum()))
    j, w = d['j'], d['w']; dom = np.r_[j[np.arange(n0), w.argmax(1)], np.zeros(len(cv), int)][first]
    np.savez(WD / 'base.npz', V=V[first], F=Fw, ori=F, N=Nn[F], part=part, mat=mat, seen=seen, atlas=atlas, dom=dom); u, k = np.unique(part, return_counts=True); print(dict(zip(u.tolist(), k.tolist())))
def ids(v, f, az, el, center, width, px):
    a, e = np.radians([az, el]); hx = A([np.cos(a), 0, np.sin(a)]); D_ = A([-np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); M = np.stack([hx, np.cross(D_, hx), D_], 1); q = (v - center) @ M; p = q.copy(); p[:, 0] = q[:, 0] * px / width + px / 2; p[:, 1] = -q[:, 1] * px / width + px / 2
    a_, b_, c_ = p[f].transpose(1, 0, 2); u = b_ - a_; t = c_ - a_; det = u[:, 0] * t[:, 1] - u[:, 1] * t[:, 0]; lo = np.maximum(0, np.ceil(np.minimum(np.minimum(a_, b_), c_)[:, :2])).astype(int); hi = np.minimum(px, np.maximum(np.maximum(a_, b_), c_)[:, :2] + 1).astype(int); dim = (hi - lo).clip(0); cnt = dim.prod(1) * (det < -1e-6)
    idx = np.repeat(np.arange(len(f)), cnt); sb = np.arange(len(idx)) - np.repeat(np.cumsum(cnt) - cnt, cnt); py, pxx = np.divmod(sb, dim[idx, 0]); pxx += lo[idx, 0]; py += lo[idx, 1]; x = pxx - a_[idx, 0]; y = py - a_[idx, 1]; s = (x * t[idx, 1] - y * t[idx, 0]) / det[idx]; r = (y * u[idx, 0] - x * u[idx, 1]) / det[idx]; ok = (s >= 0) & (r >= 0) & (s + r <= 1)
    k = idx[ok]; z = a_[k, 2] + s[ok] * u[k, 2] + r[ok] * t[k, 2]; pix = py[ok] * px + pxx[ok]; Z_ = np.full(px * px, -1e9); np.maximum.at(Z_, pix, z); out = np.full(px * px, -1); h = Z_[pix] == z; out[pix[h]] = k[h]; return out
main()
