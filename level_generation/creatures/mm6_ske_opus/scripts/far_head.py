"""far_head.py [levels 1 2 3 s0 s1 s2 s3] (partuv_venv): the head of the far levels, set on the accepted body (work/reduce/body_<level>.npz) -> work/reduce/geo_<level>.npz. Numbers in far_head.json.
Skull and jaw: thinned by plain quadrics, as wide, high and deep as before; the skull from level 2 on as one closed skin without cheek-arch holes and inside. Each row of teeth: one bow with a front and a biting edge, the single teeth come
from the texture. Behind it the dark of the mouth and the dark sheet between the jaw branches."""
import sys, json
from far_geo import *
K = json.loads((P / 'scripts/far_head.json').read_text()); S = np.load(P / 'work/frozen/s_skull.npz'); HJ = json.loads((P / 'scripts/head.json').read_text()); CE = np.array([HJ['at'][0], HJ['at'][1] + HJ['arc'] * HJ['scale'][1]])
def shell(v, f, c, na=72, ne=44):
    """the skull as one closed skin without holes and handles: from the middle outwards to the last surface in every direction (cheek arches become bulges, sockets and nose stay hollows)"""
    el = np.pi * (np.arange(1, ne) / ne) - np.pi / 2; az = 2 * np.pi * np.arange(na) / na; D = np.array([[np.cos(e) * np.sin(a), -np.cos(e) * np.cos(a), np.sin(e)] for e in el for a in az] + [[0, 0, -1.], [0, 0, 1.]]); A = v[f[:, 0]]; e1, e2 = v[f[:, 1]] - A, v[f[:, 2]] - A; s = c - A; q = np.cross(s, e1); r = np.zeros(len(D))
    for i, d in enumerate(D): h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-16, 1e-16, a); u = (s * h).sum(1) / a; w = (q @ d) / a; x = (e2 * q).sum(1) / a; k = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (x > 0); r[i] = x[k].max() if k.any() else 0
    assert (r > .01).all(), 'the middle lies outside'; R = r[:-2].reshape(ne - 1, na); G = [];
    for i in range(ne - 2):
        for j in range(na): a, b, e, h = i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j; G += [[a, b, e], [a, e, h]]
    n = (ne - 1) * na; G += [[n, (j + 1) % na, j] for j in range(na)] + [[n + 1, n - na + j, n - na + (j + 1) % na] for j in range(na)]; return c + D * r[:, None], np.array(G, 'i4')
def skull(L, l, tris, grow):
    """plain quadrics: of LOD0's own skull for level 1, of the closed skin below that (outline overlaps LOD0 by 0.98 / 0.97 / 0.94 at 328 / 164 / 70 triangles; quadrics with weights for the face gave 0.95 / 0.92 / 0.82)"""
    if K[l].get('own'): return slim(L, 'Skull', ['Skull'], tris)
    v, f = S['Skull|hv'].astype(float), S['Skull|hf']; q, g = shell(v, f, np.array(K['middle'])); r = igl.qslim(np.asfortranarray(q), np.asfortranarray(g.astype(np.int32)), tris, False); U, G = np.array(r[0]), np.array(r[1]); j = np.unique(G); G = np.searchsorted(j, G); U = U[j]; c = (v.min(0) + v.max(0)) / 2; U = c + (U - (U.min(0) + U.max(0)) / 2) * np.clip(np.ptp(v, axis=0) / np.ptp(U, axis=0), .97, 1.08)
    area = np.linalg.norm(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]), axis=1); G = G[area > 1e-8]; fn = np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]); vn = np.zeros_like(U); [np.add.at(vn, G[:, k], fn) for k in range(3)]; U = U + un(vn) * grow
    fm = faces('Skull'); L.add('Skull', U, G, smooth_n(U, G, fm), near_w(U, fm), ids('Skull', 'Dark.mouth') + (ids('Eye.*') if l == '3' else []))
def jaw(L, angles, sides=3):
    """the jaw below level 1: a bow with three sides through sections at these angles round the arch (degrees from the front), each as high as LOD0 there; quadrics made the chin so thick that it swallowed the lower teeth"""
    t = S['Jaw|lv'][S['Jaw|lf']]; rng = np.random.default_rng(0); r = rng.random((400 * len(t), 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; T = np.repeat(t, 400, 0); p = T[:, 0] + (T[:, 1] - T[:, 0]) * r[:, :1] + (T[:, 2] - T[:, 0]) * r[:, 1:]; d = p[:, :2] - CE; an = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); rd = np.linalg.norm(d, axis=1); R_ = []
    for a in angles:
        k = np.abs(an - a) < 5; z, q = p[k, 2], rd[k]; lo, hi = np.percentile(z, 2), np.percentile(z, 98); h = hi - lo; u = np.array([np.sin(np.radians(a)), -np.cos(np.radians(a)), 0]); ce = np.r_[CE, 0]; ot, ob, im = np.percentile(q[z > hi - .3 * h], 85), np.percentile(q[z < lo + .4 * h], 92), np.percentile(q, 6); R_.append([ce + u * ot + [0, 0, hi], ce + u * ob + [0, 0, lo], ce + u * im + [0, 0, (lo + hi) / 2]])
    v, f, n = loft(np.array(R_), np.zeros((len(angles), 3, 3))); fm = faces('Jaw'); L.add('Jaw', v, f, smooth_n(v, f, fm), near_w(v, fm), ids('Jaw'))
def row(L, name, seg, edge, out=0., tall=1., root=None):
    """a row of teeth as a bow; root: so much higher (m, front and back) into the bone, with the bone's paint, so that no dark shows between the upper row and the bone"""
    v = S[name + '|hv'].astype(float); d = v[:, :2] - CE; an = np.arctan2(d[:, 0], -d[:, 1]); r = np.linalg.norm(d, axis=1); A = np.linspace(an.min(), an.max(), seg + 1); up = name.endswith('up'); wid = max((an.max() - an.min()) / seg * .5, np.radians(9)); R3 = []
    for a in A:
        k = np.abs(an - a) < wid; dr = np.array([np.sin(a), -np.cos(a)]); q = np.percentile(r[k], 93) if seg > 4 else np.percentile(r[k], 80 if seg < 3 else 88) / np.cos((A[1] - A[0]) / 2) ** (0 if seg < 3 else .5) + out; g, b = (np.percentile(v[k, 2], 97), np.percentile(v[k, 2], 4)) if up else (np.percentile(v[k, 2], 3), np.percentile(v[k, 2], 96)); b = g + (b - g) * tall; g = g + (root[0] + (root[1] - root[0]) * np.clip((np.degrees(abs(a)) - 30) / 30, 0, 1) if root else 0); R3.append([np.r_[CE + dr * q, g], np.r_[CE + dr * q, b], np.r_[CE + dr * q * .84, b]])
    V = np.array(R3).reshape(-1, 3); F = []; N = []
    for i in range(seg):
        for j in range(2 if edge else 1):
            a, b, c, e = i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j
            for t in ((a, b, c), (a, c, e)): F.append(t)
    F = np.array(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); m = V[F].mean(1); front = np.arange(len(F)) % (4 if edge else 2) < 2; want = np.where(front[:, None], np.c_[m[:, :2] - CE, np.zeros(len(m))], [0, 0, -1. if up else 1.]); F = np.where(((fn * want).sum(1) < 0)[:, None], F[:, ::-1], F); vd = np.c_[un(V[:, :2] - CE), np.zeros(len(V))]; N = np.where(front[:, None, None], vd[F], want[:, None])
    fm = faces(name); L.add(name, V, F, un(N), near_w(V, fm), ids(name, 'Dark.mouth') + (ids('Skull') if root else []))
def eyes(L, s):
    """the last two parts, a little larger about their middles: a ball of a few triangles is smaller than the round one"""
    for i in (-1, -2): v = L.v[i]; c = (v.min(0) + v.max(0)) / 2; L.v[i] = c + (v - c) * s
def dark(L, tris, rows):
    """the body behind the teeth and the sheet between the jaw branches (last six corners)"""
    v, f = S['Dark.mouth|lv'].astype(float), S['Dark.mouth|lf']; n = len(v) - 6; box = f[(f < n).all(1)]; i = np.flatnonzero(Q['part'] == PN.index('Dark.mouth')); assert np.allclose(Q['v'][i], v, atol=1e-6); W = Q['w'][i]; U, G = v[:n], box
    if tris < len(box): c = np.arange(n // 4); c = c[np.unique(np.round(np.linspace(0, len(c) - 1, {24: 3, 14: 2}[tris] + 1)).astype(int))]; pick = np.concatenate([c + r * (n // 4) for r in range(4)]); m = len(c); U = v[pick]; W0 = W[pick]; G = [[r * m + i, r * m + i + 1, (r + 1) % 4 * m + i + 1] for r in range(4) for i in range(m - 1)] + [[r * m + i, (r + 1) % 4 * m + i + 1, (r + 1) % 4 * m + i] for r in range(4) for i in range(m - 1)] + [[0, m, 2 * m], [0, 2 * m, 3 * m], [m - 1, 3 * m - 1, 2 * m - 1], [m - 1, 4 * m - 1, 3 * m - 1]]; G = np.array(G); t = U[G]; G = G if np.einsum('ij,ij->', t[:, 0], np.cross(t[:, 1], t[:, 2])) > 0 else G[:, ::-1]
    else: W0 = W[:n]
    if K['front only'] and tris == 14: G = G[np.abs(un(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]]))[:, 2]) < .5]; G = G[(un(np.cross(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]])) * un(np.c_[U[G].mean(1)[:, :2] - CE, np.zeros(len(G))])).sum(1) > .2]
    k = np.concatenate([[n + 2 * r, n + 2 * r + 1] for r in rows]); H = np.array([t for r in range(len(rows) - 1) for t in ((2 * r, 2 * r + 1, 2 * r + 3), (2 * r, 2 * r + 3, 2 * r + 2))])
    for V_, F_, w in ((U, G, W0), (v[k], H, W[k])): fn = un(np.cross(V_[F_[:, 1]] - V_[F_[:, 0]], V_[F_[:, 2]] - V_[F_[:, 0]])); L.add('Dark.mouth', V_, F_, np.repeat(fn[:, None], 3, 1), w, ids('Dark.mouth'))
if __name__ == '__main__':
    for l in sys.argv[1:] or ('1', '2', '3', 's0', 's1', 's2', 's3'):
        k = K[l]; L = Level(); skull(L, l, k['Skull'], k.get('grow', 0))
        if isinstance(k['Jaw'], list): jaw(L, k['Jaw'])
        else: slim(L, 'Jaw', ['Jaw'], k['Jaw'], k.get('grow', 0)); a, b = S['Jaw|lv'], L.v[-1]; g_ = 2 * k.get('grow', 0); L.v[-1] = L.src[-1] = (a.min(0) + a.max(0)) / 2 + (b - (b.min(0) + b.max(0)) / 2) * np.minimum((np.ptp(a, axis=0) + g_) / np.ptp(b, axis=0), 1)
        if 'teeth' in k: u = k.get('upper', {}); row(L, 'Teeth.up', *k['teeth'][:3], u.get('tall', (k['teeth'] + [1.])[3]), u.get('root')); row(L, 'Teeth.low', *k['teeth']); slim(L, 'Eye', ['Eye.*'], k['eye']); eyes(L, k.get('wide eye', 1.)); dark(L, k['dark'], k['sheet'])
        z = np.load(O / f'body_{l}.npz'); g = z['grp']; L.v.append(z['v']); L.f.append(z['f'] + L.o); L.o += len(z['v']); L.n.append(z['n']); L.src.append(z['src']); L.grp.append(np.c_[g, np.full((len(g), 80 - g.shape[1]), -1)]); L.w.append(z['w']); L.lab += list(z['lab'].astype(str)); L.save(O / f'geo_{l}.npz')
