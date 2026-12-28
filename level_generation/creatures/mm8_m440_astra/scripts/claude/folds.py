"""folds.py [npz] [clips]: skin that stands out as a sharp pointed fold in a clip. For every inner edge of the skin: the angle between its two faces, outwards folds only (a ridge), sharper than 100 degrees in the pose, less than 60 in rest,
and the height of the ridge over the line of its neighbours. Prints per clip the worst ridges with place, bones and frame."""
import sys
from posed import *
def run(m, roles, show=6, step=2, only=('Skin',)):
    f = m['f']; gp = m['parts'].astype(str); vb = m['vb']; key = np.round(vb, 2); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); F = w[f]; first = np.unique(w, return_index=True)[1]; skin = np.isin(gp[f[:, 0]], SK)
    F = F[skin]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; E = {}
    for t, q in enumerate(F):
        for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): E.setdefault((min(q[a], q[b]), max(q[a], q[b])), []).append((t, q[c]))
    e = A([(a, b, x[0][0], x[1][0], x[0][1], x[1][1]) for (a, b), x in E.items() if len(x) == 2]); V0, j, ww = vb[first], m['j'][first], m['w'][first]; own = np.array(J)[j[np.arange(len(j)), ww.argmax(1)]]
    def ang(v):
        n = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); n = unit(n); c = (n[e[:, 2]] * n[e[:, 3]]).sum(1); out = ((v[e[:, 5]] - v[e[:, 0]]) * n[e[:, 2]]).sum(1); g = np.degrees(np.arccos(np.clip(c, -1, 1))); L = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); h = np.minimum(np.linalg.norm(v[e[:, 4]] - v[e[:, 0]], axis=1), np.linalg.norm(v[e[:, 5]] - v[e[:, 0]], axis=1)); return np.where(out < 0, g, -g), np.minimum(L, h)
    g0, _ = ang(V0); tot = {}
    for role in roles:
        p, r = clip(role); best = {}
        for i in range(0, len(p), step):
            v = fit.skinned(V0 / 1000, j, ww, p[i], r[i]) * 1000; g, s = ang(v)
            for k in np.where((g > 100) & (g0 < 60) & (s > 18))[0]:
                if g[k] * s[k] > best.get(k, (0,))[0]: best[k] = (g[k] * s[k], i, g[k], s[k], v[e[k, 0]])
        L = sorted(best.items(), key=lambda q: -q[1][0]); tot[role] = len(L); print(role, 'sharp ridges', len(L))
        for k, b in L[:show]: a, c = e[k, :2]; print('   frame %3d angle %3.0f (rest %3.0f) size %3.0f mm  verts %s %s bones %s %s rest place %s' % (b[1], b[2], g0[k], b[3], a, c, own[a], own[c], V0[a].round(0)))
    return tot, w, first
unit = fit.unit; SK = None
if __name__ == '__main__':
    m = dict(np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/c/M440.npz')); names = np.unique(m['parts'].astype(str)); SK = [n for n in names if n in ('ArmL', 'ArmR', 'LegL', 'LegR', 'Nape', 'Torso', 'Trunk', 'Body', 'Chest', 'Barrel')]; print('skin parts', *SK); run(m, sys.argv[2:] or ['Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'])
