"""head_fine.py (claude_shared/meshlab_venv for "thin", partuv_venv for "fine"): the accepted thin skull (work/before_spots/s_skull.npz) stays as it is; only the smooth dome gives triangles away and the outline at the nose bone and the outer socket edge gets them.
head_fine.py thin <tris to take from the dome> ; head_fine.py fine <tris wanted> -> work/head/fine.npz v, f (placed). Zones and dome in head.json "fine"."""
import sys, json, collections
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; H = P / 'work/head'; K = json.loads((P / 'scripts/head.json').read_text()); S0, O0 = np.array(K['scale']), np.array(K['at']); Q = K['fine']; mode, n = sys.argv[1], int(sys.argv[2])
un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-15); nor = lambda v, f: np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
def zone(p): q = (p - O0) / S0; q = np.c_[np.abs(q[:, 0]), q[:, 1:]]; return np.max([np.clip((1.25 - np.linalg.norm((q - z['at']) / z['size'], axis=1)) * 4, 0, 1) * z['w'] for z in Q['zones']], axis=0)
if mode == 'thin':
    import pymeshlab as ml
    z = np.load(P / 'work/before_spots/s_skull.npz'); v, f = z['Skull|lv'].astype(float), z['Skull|lf'].astype('i4'); q = (v - O0) / S0; D = Q['dome']; ok = ((q[:, 2] > D['z']) & (q[:, 1] > D['front'])) | ((q[:, 1] > D['back']) & (q[:, 2] > D['low'])); ok &= zone(v) <= 0; fs = ok[f].all(1); s = ml.MeshSet(); s.add_mesh(ml.Mesh(v, f, f_scalar_array=fs.astype(float))); s.compute_selection_by_condition_per_face(condselect='(fq > 0.5)')
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(fs.sum()) - n, qualitythr=.3, preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.002, autoclean=False, selected=True); m = s.current_mesh(); V, F = m.vertex_matrix(), m.face_matrix(); u, i = np.unique(F, return_inverse=True); V, F = V[u], i.reshape(-1, 3)
    from scipy.spatial import cKDTree
    k = np.unique(f[~fs]); d = cKDTree(V).query(v[k])[0]; print('dome', fs.sum(), 'of', len(f), '-> whole', len(F), '; the rest moved at most', d.max()); np.savez(H / 'fine_in.npz', v=V, f=F); sys.exit()
import igl
hv, hf = [np.load(H / 'v_skull_hi.npz')[k] for k in 'vf']; hv, hf = hv.astype(float), hf.astype(np.int64); hn = un(nor(hv, hf))
def near(p): d, i, c = igl.point_mesh_squared_distance(np.asarray(p, float), hv, hf)[:3]; return np.asarray(c), np.sqrt(np.asarray(d).ravel()), np.asarray(i).ravel()
zone0 = zone
def zone(p):
    """as above, but not inside the nose: only the bone round the opening"""
    w = zone0(p); c, _, t = near(p); n = hn[t]; q = (p - O0) / S0; box = (np.abs(q[:, 0]) < .14) & (q[:, 2] < -.045) & (q[:, 2] > -.26) & (q[:, 1] < -.2); inside = (n[:, 0] * np.sign(q[:, 0]) < .1) & (n[:, 1] > -.6) | (np.abs(q[:, 0]) < .035); return np.where(box & (inside | (q[:, 1] > -.36)), 0, w)
z = np.load(H / 'fine_in.npz'); v, f = [tuple(x) for x in z['v']], [tuple(x) for x in z['f'].tolist()]; v = np.array(v); f = np.array(f)
def edges(f):
    d = collections.defaultdict(list); [d[(min(a, b), max(a, b))].append(i) for i, t in enumerate(f.tolist()) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; return d
def off(v, f, k):
    """how far the faces k lie off the detailed skull: seven places a face"""
    B = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float); B /= B.sum(1)[:, None]; p = np.einsum('sk,fkc->fsc', B, v[f[k]]).reshape(-1, 3); return near(p)[1].reshape(len(k), -1)
def flips(v, f):
    """an edge turns when the two faces then lie nearer to the detailed skull and still look the same way"""
    done = 0
    for a, b in list(edges(f)):
        e = edges(f) if done and done % 1 == 0 and flips.stale else flips.e; flips.e, flips.stale = e, False; k = e.get((a, b), [])
        if len(k) != 2 or zone((v[a] + v[b])[None] / 2)[0] <= 0: continue
        i, j = k; t = f[i].tolist(); s = f[j].tolist(); c = next(x for x in t if x not in (a, b)); d = next(x for x in s if x not in (a, b))
        if (min(c, d), max(c, d)) in e: continue
        q = t.index(a); p1, p2 = (a, b) if t[(q + 1) % 3] == b else (b, a); G = np.array([[c, p1, d], [c, d, p2]]); n0, n1 = un(nor(v, f[[i, j]])), nor(v, G); l = np.linalg.norm(n1, axis=1); hh = l / np.linalg.norm(np.stack([v[G[:, i_]] - v[G[:, i_ - 1]] for i_ in range(3)]), axis=2).max(0)
        if hh.min() < .0011 or (un(n1) @ un(n0.sum(0))).min() < .3 or un(n1)[0] @ un(n1)[1] < .2: continue
        if (off(v, G, np.arange(2)) ** 2).sum() < .8 * (off(v, f, np.array([i, j])) ** 2).sum(): f[i], f[j] = G; done += 1; flips.stale = True
    return done
def out(p, n, reach=.0028):
    """from p along its normal to the outermost place of the detailed skull that looks the same way: on a crest that is the crest itself, not the flank beside it"""
    c, d, _ = near(p); c, d = c.copy(), d.copy()
    for i in range(len(p)):
        o = p[i] - n[i] * reach; A = hv[hf[:, 0]]; e1, e2 = hv[hf[:, 1]] - A, hv[hf[:, 2]] - A; h = np.cross(n[i], e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-16, 1e-16, a); s = o - A; u = (s * h).sum(1) / a; q = np.cross(s, e1); w = (q @ n[i]) / a; r = (e2 * q).sum(1) / a; k = (u >= 0) & (w >= 0) & (u + w <= 1) & (r > 0) & (r < 2 * reach) & (hn @ n[i] > .2)
        if k.any(): r = r[k].max(); c[i] = o + n[i] * r; d[i] = abs(r - reach)
    return c, d
PIN = []
for a, b in Q['pins']: j = np.linalg.norm(v - np.array(a) / 1000, axis=1); assert j.min() < .0003, a; PIN.append(j.argmin()); v[PIN[-1]] = np.array(b) / 1000      # the tip and rim of the nose bone, by hand onto the crest of the detailed skull
fn = nor(v, f); vn = np.zeros_like(v); [np.add.at(vn, f[:, k], fn) for k in range(3)]; vn = un(vn); i = np.setdiff1d(np.flatnonzero(zone(v) > .3), PIN); c, d = out(v[i], vn[i]); k = d > .0003; moved = 0      # corners that lay inside the crest go out to it
for j, q in zip(i[k], c[k]):
    g = np.flatnonzero((f == j).any(1)); n0 = un(nor(v, f[g])); old = v[j].copy(); v[j] = q; n1 = nor(v, f[g])
    if (un(n1) * n0).sum(1).min() < .4 or (off(v, f, g) ** 2).mean() > 1.3 * (lambda x: x[0])([(off(np.vstack([v[:j], old[None], v[j + 1:]]), f, g) ** 2).mean()]): v[j] = old
    else: moved += 1
print('corners moved out', moved, 'of', len(i))
flips.stale, flips.e = False, edges(f); i = np.flatnonzero(zone(v) > 0); print('zone vertices', len(i), 'off the detailed skull (mm) mean', (near(v[i])[1].mean() * 1000).round(3), 'faces of the zones', (zone(v[f].mean(1)) > 0).sum(), 'faces 95 %', (np.percentile(off(v, f, np.flatnonzero(zone(v[f].mean(1)) > 0)), 95) * 1000).round(2)); r = 0
while len(f) < n:
    e = edges(f); E = np.array([x for x in e if len(e[x]) == 2]); m = v[E].mean(1); w = zone(m); E, m, w = E[w > 0], m[w > 0], w[w > 0]; L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); fn = un(nor(v, f)); en = un(np.array([fn[e[tuple(x)]].sum(0) for x in E])); p, d = out(m, en); same = (hn[near(p)[2]] * en).sum(1); d = np.where((same > .3) & (L > .003) & (d < .5 * L), d, 0) * w; used, did = set(), 0      # the worst edges first, none beside another in the same round
    for x in np.argsort(-d)[:60]:
        a, b = E[x]; k = e[(a, b)]; ring = set(f[k].ravel().tolist())
        if d[x] <= 1e-5 or ring & used or did >= 6 or len(f) + 2 > n: continue
        o = len(v); v = np.vstack([v, p[x]]); new = []
        for i in k: t_ = f[i].tolist(); q1 = [o if y == b else y for y in t_]; q2 = [o if y == a else y for y in t_]; new.append((i, q1, q2))
        c = nor(v, np.array([y for z_ in new for y in z_[1:]])); 
        if (un(c) @ en[x]).min() < .1: v = v[:-1]; continue
        for i, q1, q2 in new: f[i] = q1; f = np.vstack([f, q2])
        used |= ring; did += 1
    flips.e, flips.stale = edges(f), False; c = flips(v, f); r += 1; print('round', r, 'split', did, 'turned', c, len(f), flush=True)
    if not did: break
k = np.flatnonzero(zone(v[f].mean(1)) > 0); print('faces of the zones', len(k), '95 % now', (np.percentile(off(v, f, k), 95) * 1000).round(2)); e = edges(f); assert all(len(x) in (2, 4) for x in e.values()), 'open edge'; np.savez(H / 'fine.npz', v=v, f=f)
