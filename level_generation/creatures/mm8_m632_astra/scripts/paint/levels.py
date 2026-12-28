"""Far levels and shadow copies of the painted candidate, on its own textures: work/ready_b3/*.glb with LOD0 only -> the same files with 3 levels and 4 shadows. levels.py
Hidden triangles go first (never drawn in 26 frames from 14 sides); the rest is collapsed onto corners that exist (meshoptimizer), so joint weights and texture places stay LOD0's; the error is
measured in the rest pose and in 9 posed frames, and in normals and texture place. The seam between head and body is held. Shadows: welded, without texture seams, drawn in behind the surface."""
import sys, subprocess, ctypes, json, os, hashlib
import numpy as np
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
import geo
from glblib import Glb
from fk import G
from rast import view
P = geo.P; R = Path(os.environ.get('LEVELS_DIR', P / 'work/ready_b3')); MO = P.parents[2] / 'build/_deps/bgfx-src/3rdparty/meshoptimizer/src'; SO = P / 'work/claude/meshopt.so'
if not SO.exists(): subprocess.run(['g++', '-O2', '-shared', '-fPIC', '-o', str(SO), str(MO / 'simplifier.cpp'), str(MO / 'allocator.cpp')], check=True)
lib = ctypes.CDLL(str(SO)); fn = lib.meshopt_simplifyWithAttributes; fn.restype = ctypes.c_size_t; ptr = lambda x: x.ctypes.data_as(ctypes.c_void_p); BORDER, SPARSE, ABS, PRUNE, REG, PERM = 1, 2, 4, 8, 16, 32
def simplify(f, v, at, wt, lock, goal, opt):
    f = np.ascontiguousarray(f, 'u4').ravel(); v = np.ascontiguousarray(v, 'f4'); at = np.ascontiguousarray(at, 'f4'); wt = np.ascontiguousarray(wt, 'f4'); lock = np.ascontiguousarray(lock, 'u1'); o = np.zeros(len(f), 'u4'); e = ctypes.c_float()
    n = fn(ptr(o), ptr(f), ctypes.c_size_t(len(f)), ptr(v), ctypes.c_size_t(len(v)), ctypes.c_size_t(12), ptr(at), ctypes.c_size_t(at.shape[1] * 4), ptr(wt), ctypes.c_size_t(len(wt)), ptr(lock), ctypes.c_size_t(goal * 3), ctypes.c_float(1e9), ctypes.c_uint(opt | SPARSE), ctypes.byref(e)); return o[:n].reshape(-1, 3).astype(int), e.value
fu = lib.meshopt_simplifyWithUpdate; fu.restype = ctypes.c_size_t
def simplify_moved(f, v, at, wt, lock, goal, opt):
    """the same, but the corners that stay move to where the outline is kept; returns also their places, attributes"""
    u, i = np.unique(f, return_inverse=True); i = np.ascontiguousarray(i.reshape(-1), 'u4').copy(); V = np.ascontiguousarray(v[u], 'f4').copy(); A = np.ascontiguousarray(at[u], 'f4').copy(); w = np.ascontiguousarray(wt, 'f4'); lk = np.ascontiguousarray(lock[u], 'u1'); e = ctypes.c_float()
    n = fu(ptr(i), ctypes.c_size_t(len(i)), ptr(V), ctypes.c_size_t(len(V)), ctypes.c_size_t(12), ptr(A), ctypes.c_size_t(A.shape[1] * 4), ptr(w), ctypes.c_size_t(len(w)), ptr(lk), ctypes.c_size_t(goal * 3), ctypes.c_float(1e9), ctypes.c_uint(opt), ctypes.byref(e)); return u, i[:n].reshape(-1, 3).astype(int), V.astype(float), A.astype(float), e.value
def carry(x, part, u, V):
    """joint weights of moved corners: from the nearest place on LOD0's own piece"""
    from scipy.spatial import cKDTree
    pv = np.empty(len(x['V']), part.dtype); pv[x['F'].ravel()] = np.repeat(part, 3); b = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6; full = np.zeros((len(x['V']), x['J'].max() + 1)); np.add.at(full, (np.arange(len(full))[:, None], x['J']), x['W']); out = np.zeros((len(V), full.shape[1]))
    for n in np.unique(pv[u]):
        T = x['F'][part == n]; S = np.einsum('bk,fkc->fbc', b, x['V'][T]).reshape(-1, 3); k = np.flatnonzero(pv[u] == n); i = cKDTree(S).query(V[k])[1]; t, c = T[i // len(b)], b[i % len(b)]; out[k] = np.einsum('vk,vkj->vj', c, full[t])
    J = np.argsort(-out, axis=1)[:, :4]; W = np.take_along_axis(out, J, 1); return J, W / W.sum(1)[:, None]
FR = [('Standing', (0,)), ('Walking', (.1, .35, .6, .85)), ('Running', (.08, .3, .55, .8)), ('Sprint', (.2, .7)), ('Attack', (.15, .27, .4, .55, .59, .64, .72, .8)), ('Hit', (.2,)), ('Fidget', (.5,)), ('Death', (.2, .4, .55, .7)), ('Dead', (1,))]
def load(prop):
    base = 'mm8_m632_crossbow_astra' if prop else 'mm8_m632'; z = Glb(R / (base + '.glb')); root = z.d['meshes'][0]; assert len(z.d['meshes']) == 1, 'pack0.py first'
    return base, z, root, [dict(a=p['attributes'], p=p, V=z.acc(p['attributes']['POSITION']).astype(float), N=z.acc(p['attributes']['NORMAL']).astype(float), T=z.acc(p['attributes']['TEXCOORD_0']).astype(float), F=z.acc(p['indices']).reshape(-1, 3).astype(int), **({} if prop else dict(J=z.acc(p['attributes']['JOINTS_0']).astype(int), W=z.acc(p['attributes']['WEIGHTS_0']).astype(float)))) for p in root['primitives']]
def poses(q, path):
    g = G('', path); sk = g.j['skins'][0]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); bones = [g.n[i]['name'] for i in sk['joints']]; out = []
    for c, us in FR:
        ts, w = g.world(c)
        for u in us: i = int(round(u * (len(ts) - 1))); z = np.stack([w[k][i] for k in bones]) @ ib; out.append(np.einsum('vk,vkab,vb->va', q['W'], z[q['J']][:, :, :3], np.c_[q['V'], np.ones(len(q['V']))]))
    return out
def seen(F, PV, up):
    hit = np.zeros(len(F))
    for v in PV:
        x = np.c_[v[:, 0], -v[:, 2], v[:, 1]] if up == 'y' else v; ce = (x.min(0) + x.max(0)) / 2; sz = np.ptp(x, axis=0).max() * 1.15
        for az, el in [(a, 5) for a in range(0, 360, 45)] + [(20, 45), (140, 45), (260, 45), (0, -35), (120, -35), (240, -35)]:
            r = np.radians([az, el]); d = np.array([np.sin(r[0]) * np.cos(r[1]), -np.cos(r[0]) * np.cos(r[1]), np.sin(r[1])]); fr = np.flatnonzero(np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]]) @ d > 0); i = view(x, F[fr], az=az, el=el, at=ce, size=sz, res=700, ss=1, buffers=True)[1]; hit += np.bincount(fr[i[i >= 0]], minlength=len(F))
    return hit
def weld(V, F):
    u, first, to = np.unique(np.round(V, 6), axis=0, return_index=True, return_inverse=True); return first, to.reshape(-1)[F]
def clean(F, V): a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); return F[np.linalg.norm(a, axis=1) > 1e-12]
GOAL = json.loads(os.environ.get('GOAL', 'null')) or dict(Body=(2280, 715, 0), Head=(1350, 390, 0), Bow=(560, 280, 134), S=(1200, 1000, 600, 350))
CORE = ('Skin', 'LegL', 'LegR', 'ArmL', 'ArmR', 'Hauberk', 'HairCap', 'Helm')      # what lies under other pieces stays whole on the far levels
THIN = ('String', 'Quarrel', 'Point', 'Apron'); SMALL = ('BeltStud', 'StudL', 'StudR', 'Strand', 'Nostril', 'Iris', 'Pupil', 'Eye', 'Pin', 'String', 'Quarrel', 'Flight'); SWELL = (0, .004, .013)      # string, bolt and the white edge of the apron stay whole on LOD1, the apron gets its own share on LOD2; no small parts on LOD3; a collapsed limb is thinner than its section, so the corners step out
OWN = json.loads(os.environ.get('OWN', 'null')) or [{}, dict(Apron=70, Plait=64, Spike=60, BracerL=16, BracerR=16, MailCuff=60, Helm=44, HairCap=30), dict(Hauberk=38, Belt=24, Scales=36, Apron=26, Mantle=16, ArmR=22, ArmL=22, LegR=20, LegL=20, PalmR=38, PalmL=38, Bark=56, Spike=50, Sleeve=16, BracerL=12, BracerR=12, BootL=26, BootR=26, MailCuff=22, Cap=12, Yoke=8, Skin=60, Beard=38, MoustacheL=8, MoustacheR=8, BrowL=4, BrowR=4, HairCap=16, Helm=28, Socket=12, Horn=36, Plait=22, Tail=6, Comb=6, Guard=6)]      # closed or thin pieces with a share of their own, hidden faces included: they do not fall apart
TWIN = ('MailCuff', 'Sleeve', 'Bark', 'Cap', 'Socket', 'Horn')      # one piece for both sides: each side is collapsed for itself, or a strip runs from leg to leg
def shells(V, F):
    """number of the connected piece of each triangle"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.unique(np.round(V[F].reshape(-1, 3), 5), axis=0, return_inverse=True)[1].reshape(-1, 3); a, b = np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]]; return connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(i.max() + 1,) * 2), directed=False)[1][i[:, 0]]
def shares(x, pt, own):
    side = x['V'][x['F']].mean(1)[:, 0] > 0
    for k, n in own.items():
        if not (pt == k).any(): continue
        if k == 'Spike':      # every spike for itself, or the smallest are cut to stubs
            i = np.flatnonzero(pt == k); c = shells(x['V'], x['F'][i])
            for q in range(c.max() + 1): m = np.zeros(len(pt), bool); m[i[c == q]] = True; yield k, m, n // (c.max() + 1)
        elif k in TWIN: yield k, (pt == k) & side, n // 2; yield k, (pt == k) & ~side, n // 2
        else: yield k, pt == k, n
def back(b, v, at, F):
    """a corner that the collapse threw more than 15 mm off its own piece goes back to where it was"""
    from scipy.spatial import cKDTree
    u, o, V, A, e = b; g = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6; far = cKDTree(np.einsum('bk,fkc->fbc', g, v[F]).reshape(-1, 3)).query(V)[0] > .015; far &= np.isin(np.arange(len(V)), o)
    if far.any(): print('    back', far.sum()); V, A = V.copy(), A.copy(); V[far], A[far] = v[u[far]], at[u[far]]
    return u, o, V, A, e
CAPPED = ('BracerL', 'BracerR', 'Spike', 'Helm', 'BootL', 'BootR', 'Sleeve', 'Horn', 'Socket')      # open tubes: a dark lid on every open end, on the corners and joints of the rim
def darkest(w, x, pt):
    """texture place of dark leather without tier colour: the darkest boot triangle (head: helmet), 5th from the bottom of the list"""
    from PIL import Image
    q = lambda n: np.asarray(Image.open(P / 'work/maps' / n).convert('RGB')).astype(float); stem = dict(Body='mm8_m632', Head='mm8_m632_head')[w]; c = q(stem + '_basecolor.png'); f = np.flatnonzero(np.isin(pt, ('BootL', 'BootR') if w == 'Body' else ('Helm',))); uv = x['T'][x['F'][f]].mean(1); N = len(c); lum = c[np.clip((uv[:, 1] * N).astype(int), 0, N - 1), np.clip((uv[:, 0] * N).astype(int), 0, N - 1)].mean(1); return uv[np.argsort(lum, kind='stable')[4]]
def lids(b, dark):
    u, o, V, A, e = b; g = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].reshape(-1); f = g[o]; one = {}; [one.setdefault(int(i), int(j)) for i, j in zip(g[o].ravel(), o.ravel())]; d = {(int(a), int(c)) for t in f for a, c in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if a != c}; nx = {c: a for a, c in d if (c, a) not in d}; tri = []
    while nx:
        i0, i = nx.popitem(); loop = [i0]
        while i != i0 and i in nx: loop.append(i); i = nx.pop(i)
        if i == i0 and len(loop) > 2: tri += [(loop[0], loop[k], loop[k + 1]) for k in range(1, len(loop) - 1)]
    tri = [t for t in tri if len(set(t)) == 3]
    if not tri: return b
    c = np.array([one[i] for t in tri for i in t]); n = np.cross(V[c[1::3]] - V[c[::3]], V[c[2::3]] - V[c[::3]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; a = A[c].copy(); a[:, :3] = np.repeat(n, 3, 0); a[:, 3:5] = dark; print('    lid', len(tri)); return np.r_[u, u[c]], np.vstack([o, np.arange(len(c)).reshape(-1, 3) + len(V)]), np.vstack([V, V[c]]), np.vstack([A, a]), e
LINING = P / 'work/claude/lining.json'
def line(prims, l):
    """a lining on the triangles that are seen from behind (the game draws front faces only): the same corners and joints, turned round. Which ones: scripts/claude/lining.py, from the rays of see.sh on the bare level"""
    key = hashlib.sha256(b''.join(np.round(x[0], 6).astype('<f4').tobytes() + x[5].astype('<i4').tobytes() for x in prims)).hexdigest()[:16]; d = json.loads(LINING.read_text()).get(f'LOD{l + 1}') if LINING.exists() and os.environ.get('LINING') != '0' else None
    if not d or d['key'] != key: print(f'LOD{l + 1} BARE, key', key); return prims
    out = []
    for w, (V, N, T, J, W, F) in enumerate(prims):
        f = F[np.array(d['faces'][w], int)][:, ::-1]; c = f.ravel(); n = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; out.append((np.vstack([V, V[c]]), np.vstack([N, np.repeat(n, 3, 0)]), np.vstack([T, T[c]]), np.vstack([J, J[c]]), np.vstack([W, W[c]]), np.vstack([F, np.arange(len(c)).reshape(-1, 3) + len(V)])))
    print(f'LOD{l + 1} lined', sum(len(x) for x in d['faces']), 'total', sum(len(x[5]) for x in out)); return out
def swell(V, F, by):
    u, i = np.unique(np.round(V, 5), axis=0, return_inverse=True); i = i.reshape(-1); f = i[F]; n = np.zeros_like(u); c = np.cross(u[f[:, 1]] - u[f[:, 0]], u[f[:, 2]] - u[f[:, 0]]); [np.add.at(n, f[:, k], c) for k in range(3)]; o = V + (n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12))[i] * by; g = V[:, 1].min(); low = V[:, 1] < g + .03; o[low, 1] = np.maximum(V[low, 1], g); return o      # not into the ground
def reduce():
    base, z, root, q = load(False); path = R / (base + '.glb'); allp = [poses(x, path) for x in q]; K = [2, 5, 7, 12, 14, 17, 19, 22, 25]; off = len(q[0]['V']); F = np.vstack([q[0]['F'], q[1]['F'] + off]); PV = [np.vstack([a, b]) for a, b in zip(*allp)]; hit = seen(F, PV, 'y'); ext = np.ptp(q[0]['V'], axis=0).max()
    print('never seen', int((hit == 0).sum()), 'of', len(F)); part = np.concatenate([geo.load(w)['part'] for w in ('Body', 'Head')]); hits = (hit[:len(q[0]['F'])], hit[len(q[0]['F']):]); both = set(map(tuple, np.round(q[0]['V'], 5))) & set(map(tuple, np.round(q[1]['V'], 5))); level = []
    for l in range(3):
        prims = []
        for w, x, h, pv, pt in (('Body', q[0], hits[0], allp[0], part[:len(q[0]['F'])]), ('Head', q[1], hits[1], allp[1], part[len(q[0]['F']):])):
            keep = (h >= 1) | ((l > 0) & np.isin(pt, CORE)); keep &= ~np.isin(pt, (SMALL if l == 2 else THIN if l == 0 else ()) + tuple(OWN[l])); at = np.hstack([x['N'], x['T']] + [pv[k] / ext for k in K]); wt = np.r_[[.05] * 3, [.25] * 2, [.35] * (3 * len(K))]; lock = np.array([tuple(p) in both for p in np.round(x['V'], 5)]) if l < 2 else np.zeros(len(x['V']), bool); f = x['F'][keep]
            if l:
                if GOAL[w][l]: u, o, V1, A1, e = simplify_moved(f, x['V'], at, wt, lock, GOAL[w][l], PRUNE); u, o, V1, A1, e = back((u, o, V1, A1, e), x['V'], at, f); o = clean(o, V1); V1 = swell(V1, o, SWELL[l])
                else: u, o, V1, A1, e = np.zeros(0, int), np.zeros((0, 3), int), np.zeros((0, 3)), np.zeros((0, at.shape[1])), 0      # every piece has its own share
                for n_, sel, goal in shares(x, np.where((pt == 'Skin') & (h < 1), '', pt), OWN[l]):
                    b_ = simplify_moved(x['F'][sel], x['V'], at, wt, lock, goal, 0)
                    if len(b_[1]) > goal * 1.1 and n_ != 'Skin': b_ = simplify_moved(x['F'][sel], x['V'], at, wt, lock, goal, PERM)      # across texture seams, never in the face
                    b_ = back(b_, x['V'], at, x['F'][sel])
                    if n_ in CAPPED: b_ = lids(b_, darkest(w, x, pt))
                    print('   ', n_, len(b_[1])); b_ = (b_[0], b_[1], b_[2] if n_ == 'Apron' else swell(b_[2], b_[1], SWELL[l]), b_[3]); o = np.vstack([o, clean(b_[1], b_[2]) + len(V1)]); u, V1, A1 = np.r_[u, b_[0]], np.vstack([V1, b_[2]]), np.vstack([A1, b_[3]])
                J1, W1 = carry(x, pt, u, V1); n1 = A1[:, :3] / (np.linalg.norm(A1[:, :3], axis=1)[:, None] + 1e-9); prims.append((V1, n1, A1[:, 3:5], J1, W1, o)); print('LOD%d' % (l + 1), w, int(keep.sum()), '->', len(o), 'error %.4f' % e); continue
            o, e = simplify(f, x['V'], at, wt, lock, GOAL[w][l], PRUNE)
            if len(o) > GOAL[w][l] * 1.03: k1 = len(o); o, e = simplify(o, x['V'], at, wt, lock * 1, GOAL[w][l], PRUNE | PERM); print('  seams crossed from', k1)
            o = clean(np.vstack([o, x['F'][np.isin(pt, THIN)]]), x['V']); prims.append((x['V'], x['N'], x['T'], x['J'], x['W'], o)); print('LOD%d' % (l + 1), w, int(keep.sum()), '->', len(o), 'error %.4f' % e)
        level.append(line(prims, l))
    sh = []; V = np.vstack([q[0]['V'], q[1]['V']]); J = np.vstack([q[0]['J'], q[1]['J']]); W = np.vstack([q[0]['W'], q[1]['W']])
    first, f = weld(V, F); keep = hit >= 1; f = f[keep]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; X = V[first]; at = np.hstack([PV[k][first] / ext for k in K]); small = np.isin(part, ['Iris', 'Pupil', 'Eye', 'StudL', 'StudR', 'BeltStud', 'BrowL', 'BrowR', 'Nostril', 'Pin', 'String'])[keep]; pk = part[keep]; w0 = weld(V, F)[1][keep]; ok = (w0[:, 0] != w0[:, 1]) & (w0[:, 1] != w0[:, 2]) & (w0[:, 2] != w0[:, 0]); f = w0[ok & ~small]
    n = np.zeros_like(X); c = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); [np.add.at(n, f[:, k], c) for k in range(3)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    for g, deep in zip(GOAL['S'], (.004, .005, .007, .009)): o, e = simplify(f, X, at, [.35] * at.shape[1], np.zeros(len(X)), g, PRUNE); o = clean(o, X); sh.append((X - n * deep, n, J[first], W[first], o)); print('shadow', len(o), 'error %.4f' % e)
    names = [root['name'] + x for x in ('_LOD1', '_LOD2', '_LOD3', '_Shadow', '_LOD1_Shadow', '_LOD2_Shadow', '_LOD3_Shadow')]
    def prim(like, V_, N_, T_, J_, W_, F_):
        u, i = np.unique(F_, return_inverse=True); at = dict(POSITION=z.add(V_[u], 'VEC3', mm=True), NORMAL=z.add(N_[u], 'VEC3'), TEXCOORD_0=z.add(T_[u], 'VEC2'), JOINTS_0=z.add(J_[u], 'VEC4', 5123), WEIGHTS_0=z.add(W_[u], 'VEC4')); return {**like, 'attributes': at, 'indices': z.add(i.reshape(-1, 1), 'SCALAR', 5123)}
    for l in range(3): z.d['meshes'].append(dict(name=names[l], primitives=[prim(x['p'], *o) for x, o in zip(q, level[l])]))
    for l, (X_, n_, J_, W_, o) in enumerate(sh): z.d['meshes'].append(dict(name=names[3 + l], primitives=[prim({k: v for k, v in q[0]['p'].items() if k != 'extensions'}, X_, n_, np.zeros((len(X_), 2)), J_, W_, o)]))
    root['extras'] = dict(openyamm_lods=[1, 2, 3], openyamm_shadow_lods=[4, 5, 6, 7]); z.write(P / 'work/tmp' / (base + '.glb')); (P / 'work/tmp' / (base + '.glb')).replace(path)
def bow():
    base, z, root, q = load(True); x = q[0]; ext = np.ptp(x['V'], axis=0).max(); hit = seen(x['F'], [x['V']], 'y')
    for l in range(3):
        f = x['F'][hit >= (1, 4, 12)[l]]; o, e = simplify(f, x['V'], np.hstack([x['N'], x['T']]), [.05] * 3 + [.2] * 2, np.zeros(len(x['V'])), GOAL['Bow'][l], PRUNE)
        if len(o) > GOAL['Bow'][l] * 1.05: o, e = simplify(o, x['V'], np.hstack([x['N'], x['T']]), [.05] * 3 + [.2] * 2, np.zeros(len(x['V'])), GOAL['Bow'][l], PRUNE | PERM)
        o = clean(o, x['V']); u, i = np.unique(o, return_inverse=True); print('bow LOD%d' % (l + 1), len(o), 'error %.4f' % e); z.d['meshes'].append(dict(name=root['name'] + '_LOD%d' % (l + 1), primitives=[{**x['p'], 'attributes': dict(POSITION=z.add(x['V'][u], 'VEC3', mm=True), NORMAL=z.add(x['N'][u], 'VEC3'), TEXCOORD_0=z.add(x['T'][u], 'VEC2')), 'indices': z.add(i.reshape(-1, 1), 'SCALAR', 5123)}]))
    root['extras'] = dict(openyamm_lods=[1, 2, 3]); z.write(P / 'work/tmp' / (base + '.glb')); (P / 'work/tmp' / (base + '.glb')).replace(R / (base + '.glb'))
if __name__ == '__main__': reduce(); bow()
