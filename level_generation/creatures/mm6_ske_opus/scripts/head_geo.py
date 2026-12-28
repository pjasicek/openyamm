"""head_geo.py (Blender): the new head after the installed skull. Source: work/head/src.npz (head_src.py), the 16k sculpt with single teeth. -> work/head/s_skull.npz (detailed parts), work/head/body.npz (frozen body with the new head parts,
everything else untouched), work/head/v_low.npz and v_high.npz for pictures. Settings in head.json: size and place, jaw opening, triangles per part, eyes."""
import bpy, json, sys, collections
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; W = P / 'work'; H = W / 'head'; K = json.loads((P / 'scripts/head.json').read_text()); s = np.load(H / 'src.npz'); S0, O0 = np.array(K['scale']), np.array(K['at']); un = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
u, g = np.unique(np.round(s['st_v'], 6), axis=0, return_inverse=True); g = g.ravel()[s['st_f']]; c = s['st_c']; g_ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])
def compact(v, f): i, q = np.unique(f, return_inverse=True); return v[i], q.reshape(-1, 3)
def loops(f):
    """open edges as closed chains"""
    d = collections.Counter(); [d.update([(t[0], t[1]), (t[1], t[2]), (t[2], t[0])]) for t in f.tolist()]; nx = collections.defaultdict(list); [nx[a].append(b) for a, b in d if (b, a) not in d]; out = []
    while any(nx.values()):
        a = next(k for k, x in nx.items() if x); ch = [a]; 
        while nx[ch[-1]]:
            b = nx[ch[-1]].pop(); 
            if b == ch[0]: break
            ch.append(b)
        if len(ch) > 2: out.append(ch)
    return out
def fill(v, f, how=None):
    """every hole gets a lid: a fan to its middle; how(loop points) may give rings on the way (the great hole under the skull)"""
    v = v.copy(); f = f.copy()
    for ch in loops(f):
        ring = np.array(ch); mid = v[ring].mean(0); steps = how(v[ring]) if how else []
        for r in steps: n = len(v); v = np.vstack([v, r]); new = np.arange(n, n + len(ring)); q = np.roll(ring, -1), np.roll(new, -1); f = np.vstack([f, np.c_[q[0], ring, new], np.c_[q[0], new, q[1]]]); ring = new; mid = r.mean(0)
        n = len(v); v = np.vstack([v, mid]); f = np.vstack([f, np.c_[np.roll(ring, -1), ring, np.full(len(ring), n)]])
    return v, f
def clean(v, f):
    """no edge with three faces: the smaller of the double faces go"""
    while True:
        d = collections.defaultdict(list); [d[e].append(i) for i, t in enumerate(f.tolist()) for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; bad = [x for x in d.values() if len(x) > 1]
        if not bad: return v, f
        a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f = np.delete(f, [min(x, key=lambda i: a[i]) for x in bad], 0)
place = lambda v: v * S0 + O0
def tunnel(v, f, hit):
    """of the marked faces only those that hang together with what is seen straight through the nose opening"""
    t = v[f]; seed = []
    for x in (-.025, .025):
        for z in (-.16, -.13): 
            o = np.array([x, -1., z]); d = np.array([0, 1., 0]); e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12; a = np.where(ok, a, 1); s_ = o - t[:, 0]; u_ = (s_ * h).sum(1) / a; q = np.cross(s_, e1); w = q @ d / a; r = (e2 * q).sum(1) / a; k = ok & (u_ >= 0) & (w >= 0) & (u_ + w <= 1) & (r > 0); seed.append(np.where(k, r, 9).argmin())
    at = collections.defaultdict(list); [at[x].append(i) for i in np.flatnonzero(hit) for x in f[i]]; got, todo = set(), [i for i in seed if hit[i]]; print('seeds in the tunnel', len(todo))
    while todo:
        i = todo.pop()
        if i in got: continue
        got.add(i); todo += [k for x in f[i] for k in at[x] if k not in got]
    out = np.zeros(len(f), bool); out[list(got)] = True; return out
# skull: neck stub off, a rim that goes up into the skull instead
v, f = clean(*compact(u, g[(c == 0) & g_ok])); x = v[f].mean(1); C = K['cut']; plane = lambda p: p[:, 2] - (C['z'] + C['slope'] * (p[:, 1] - C['y'])); stub = (plane(v)[f] < 0).any(1) & (np.abs(x[:, 0]) < C['wide']) & (x[:, 1] > C['front']); v, f = compact(v, f[~stub])
for at_ in K['nicks']['Skull']: v, f = compact(v, f[np.linalg.norm(v[f].mean(1) - at_, axis=1) > K['nicks']['r']])
q = K['nose']; m_ = v[f].mean(1); hit = (np.abs(m_[:, 0]) < q[0]) & (m_[:, 1] > q[1]) & (m_[:, 1] < .03) & (m_[:, 2] > q[2]) & (m_[:, 2] < q[3]); hit = tunnel(v, f, hit); print('nose tunnel', hit.sum(), 'faces'); v, f = compact(v, f[~hit])      # 7 cm deep with a paper-thin wall: closed behind the rim
for q in K['nicks']['sockets']: m_ = v[f].mean(1); n_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); hit = (np.linalg.norm(m_ - q[:3], axis=1) < q[3]) & (n_[:, 1] < 0); print('socket patch', hit.sum(), 'faces'); v, f = compact(v, f[~hit])      # torn back of a socket: cut out, closed by fill
big = lambda p: [p * (1 - k) + (p.mean(0) + [0, 0, up]) * k for k, up in ((.10, .0), (.22, .035), (.42, .12))] if len(p) > 30 and np.ptp(p, axis=0).max() > .15 else []
for ch in loops(f):      # an even rim: the cut ring onto the plane
    if len(ch) > 30 and np.ptp(v[ch], axis=0).max() > .15: v[ch, 2] -= plane(v[ch]) * .9; print('stub cut, rim of', len(ch), 'at', place(v[ch]).mean(0).round(4), 'size', np.ptp(place(v[ch]), axis=0).round(4))
v, f = fill(v, f, big); HI = {'Skull': (place(v), f)}
v, f = clean(*compact(u, g[(c == 1) & g_ok]))
for at_ in K['nicks']['Jaw']: v, f = compact(v, f[np.linalg.norm(v[f].mean(1) - at_, axis=1) > K['nicks']['r']])
HI['Jaw'] = (place(v), fill(v, f)[1]) if not loops(f) else (lambda q: (place(q[0]), q[1]))(fill(v, f))
TE = []
for k in range(2, c.max() + 1):
    f = g[(c == k) & g_ok]; x = u[f].mean(1); an = np.arctan2(x[:, 0], -(x[:, 1] - K['arc'])); cuts = [an < 9] if len(f) < 150 else [an < (an.min() + an.max()) / 2, an >= (an.min() + an.max()) / 2]      # one piece of the source is two teeth in one
    for q in cuts: v, f_ = compact(u, f[q]); TE.append((place(v), f_))
zc = np.array([(t[0][:, 2].min() + t[0][:, 2].max()) / 2 for t in TE]); up = zc > np.sort(zc)[np.argmax(np.diff(np.sort(zc)))] ; print('teeth', up.sum(), 'above', (~up).sum(), 'below')
def tooth(v, up, plain=False):
    """front, sides and biting edge of one tooth as 14 triangles: four corners at three heights; its back is hidden by the dark of the mouth"""
    m = (v.min(0) + v.max(0)) / 2; d = un(np.array([m[0], m[1] - (O0[1] + K['arc'] * S0[1]), 0.])); t = np.array([-d[1], d[0], 0.]); z0, z1 = (v[:, 2].max(), v[:, 2].min()) if up else (v[:, 2].min(), v[:, 2].max()); P_ = []
    for h, wide in ((0., 1.), (.97, .96)) if plain else ((0., .97), (.5, 1.), (.97, .9)):
        z = z0 + (z1 - z0) * h; q = v[np.abs(v[:, 2] - z) < abs(z1 - z0) * .22]; a, b = q @ t, q @ d; am, aw = (a.min() + a.max()) / 2, np.ptp(a) / 2 * wide; bk = b.min() + .35 * np.ptp(b)
        for A, B in ((-aw, bk), (-aw * .78, b.max() * 1.), (aw * .78, b.max()), (aw, bk)): P_.append(t * (am + A) + d * B + [0, 0, z])
    P_ = np.array(P_); P_[:4, 2] += (.0005 if up else -.0005); F = []
    for r in range(len(P_) // 4 - 1):
        for k in range(3): a, b, e, h = r * 4 + k, r * 4 + k + 1, r * 4 + k + 5, r * 4 + k + 4; F += [[a, b, e], [a, e, h]]
    l = len(P_) - 4; F += [[l, l + 1, l + 2], [l, l + 2, l + 3]]; F = np.array(F); n = np.cross(P_[F[0, 1]] - P_[F[0, 0]], P_[F[0, 2]] - P_[F[0, 0]]); fr = np.cross(P_[F[2, 1]] - P_[F[2, 0]], P_[F[2, 2]] - P_[F[2, 0]]); return P_, F if fr @ d > 0 else F[:, ::-1]
def join(q): n = np.cumsum([0] + [len(x[0]) for x in q]); return np.concatenate([x[0] for x in q]), np.concatenate([np.asarray(x[1]) + k for x, k in zip(q, n)])
LO = {}
for name, k in (('Teeth.up', True), ('Teeth.low', False)): HI[name] = join([t for t, b in zip(TE, up) if b == k]); q = [t[0] for t, b in zip(TE, up) if b == k]; back = np.argsort([-x[:, 1].mean() for x in q])[:6]; LO[name] = join([tooth(x, k, i in back) for i, x in enumerate(q)])
def ball(at, r, n, rows, half=False):
    """a ball as rings about the axis that looks forward; half: only what can be seen from in front"""
    V = [at + [0, -r, 0]]; F = []; A = np.linspace(0, np.pi * (.62 if half else 1), rows + 1)[1:]
    for a in A: 
        if a > np.pi - 1e-6: break
        w = np.arange(n) * 2 * np.pi / n + (len(V) // n % 2) * np.pi / n; V += list(at + np.c_[np.sin(a) * np.cos(w), np.full(n, -np.cos(a)), np.sin(a) * np.sin(w)] * r)
    V = np.array(V); R_ = (len(V) - 1) // n; F += [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)]
    for q in range(R_ - 1):
        a, b = 1 + q * n, 1 + (q + 1) * n; o = q % 2
        for i in range(n): j = (i + 1) % n; F += [[a + i, a + j, b + i + 0], [a + j, b + j, b + i]] if not o else [[a + i, a + j, b + j], [a + i, b + j, b + i]]
    if not half: V = np.vstack([V, at + [0, r, 0]]); a = 1 + (R_ - 1) * n; F += [[a + i, a + (i + 1) % n, len(V) - 1] for i in range(n)]
    F = np.array(F); n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); flip = (n_ * (V[F].mean(1) - at)).sum(1) < 0; F[flip] = F[flip][:, ::-1]; return V, F
E = K['eye']
for sd, x in (('L', 1), ('R', -1)): at = np.array([x * E['x'], E['y'], E['z']]); HI['Eye.' + sd] = ball(at, E['r'], 40, 20); LO['Eye.' + sd] = ball(at, E['r'], E['n'], E['rows'], True)
# the dark of the mouth: a closed bow behind both rows of teeth, its upper edge fixed to the skull, its lower one to the jaw
arc = []; M = K['mouth']
for a in np.radians(np.linspace(-M['open'], M['open'], M['n'])): d = np.array([np.sin(a), -np.cos(a)]); arc.append(d)
allt = np.concatenate([t[0] for t in TE])[:, :2]; ce = np.array([O0[0], O0[1] + K['arc'] * S0[1]]); D = []
for d in arc: q = allt - ce; r = np.linalg.norm(q, axis=1); k = (q @ d) / r > np.cos(np.radians(14)); D.append(ce + d * (np.percentile(r[k], 4) + M['off'])); 
D = np.array(D); I_ = ce + (D - ce) * M['thick']; zt, zb = O0[2] + M['top'] * S0[2], O0[2] + M['bottom'] * S0[2]; n = len(D); V = np.vstack([np.c_[D, np.full(n, zt)], np.c_[D, np.full(n, zb)], np.c_[I_, np.full(n, zb)], np.c_[I_, np.full(n, zt)]]); F = []
for r in range(4):
    for i in range(n - 1): a, b, e, h = r * n + i, r * n + i + 1, ((r + 1) % 4) * n + i + 1, ((r + 1) % 4) * n + i; F += [[a, b, e], [a, e, h]]
F += [[0, n, 2 * n], [0, 2 * n, 3 * n], [n - 1, 3 * n - 1, 2 * n - 1], [n - 1, 4 * n - 1, 3 * n - 1]]; F = np.array(F); mid = V.mean(0); t_ = V[F]; sgn = np.einsum('ij,ij->', t_[:, 0], np.cross(t_[:, 1], t_[:, 2])); F = F if sgn > 0 else F[:, ::-1]; HI['Dark.mouth'] = LO['Dark.mouth'] = (V, F); mouth_w = np.r_[np.zeros(n), np.ones(n), np.ones(n), np.zeros(n)]
# thinning of skull and jaw, the face keeps more
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def thin(name, v, f, tris):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); q = (v - O0) / S0; k = K['keep'][name]
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; J = [HI[x] for x in ('Skull', 'Jaw')]; B = BVHTree.FromPolygons(np.concatenate([x[0] for x in J]).tolist(), np.concatenate([J[0][1], J[1][1] + len(J[0][0])]).tolist()); fn = un(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); vn = np.zeros_like(v); [np.add.at(vn, f[:, i], fn) for i in range(3)]; vn = un(vn)
    i_ = np.arange(48) + .5; el = 1 - 1.55 * i_ / 48; ph = i_ * 2.39996; DR = np.c_[np.sqrt(1 - el ** 2) * np.cos(ph), np.sqrt(1 - el ** 2) * np.sin(ph), el]; DR = DR[(DR[:, 1] < .55)]      # from where it is looked at: all round but the very underside
    seen = np.array([np.mean([max(n @ d, 0) * (B.ray_cast(Vector(p + n * 4e-4), Vector(d))[0] is None) if n @ d > .05 else 0 for d in DR]) for p, n in zip(v, vn)]); seen = np.clip(seen / np.percentile(seen, 70), 0, 1)
    w = np.full(len(v), k['rest'], float)
    for b in k['zones']: d = np.linalg.norm((np.c_[np.abs(q[:, 0]), q[:, 1:]] - b['at']) / b['size'], axis=1); w = np.maximum(w, b['w'] * np.clip(1.6 - d, 0, 1))
    deep = np.any([np.linalg.norm((np.c_[np.abs(q[:, 0]), q[:, 1:]] - b['at']) / b['size'], axis=1) < 1 for b in k['zones'] if b.get('deep')] or [np.zeros(len(v), bool)], axis=0); w = w * np.maximum(.06 + .94 * np.clip(seen / .35, 0, 1), deep * .45);
    import subprocess; np.savez(H / f'thin_{name}.npz', v=v, f=f, w=.02 + w ** 1.5, tris=tris); subprocess.run([str(P.parent / 'claude_shared/meshlab_venv/bin/python'), str(P / 'scripts/head_thin.py'), str(H / f'thin_{name}.npz'), str(H / f'thin_{name}_out.npz')], check=True, env={'PATH': '/usr/bin:/bin'}); z_ = np.load(H / f'thin_{name}_out.npz'); V_, T_ = z_['v'], z_['f']
    print(name, len(f), '->', len(T_)); return V_, T_
LO['Jaw'] = thin('Jaw', *HI['Jaw'], K['tris']['Jaw'])
import subprocess; np.savez(H / 'v_skull_hi.npz', v=HI['Skull'][0], f=HI['Skull'][1]); [subprocess.run([str(P.parent / f'claude_shared/{e}/bin/python'), str(P / 'scripts/head_fine.py'), m_, str(n)], check=True, env={'PATH': '/usr/bin:/bin'}) for e, m_, n in (('meshlab_venv', 'thin', K['fine']['take']), ('partuv_venv', 'fine', K['tris']['Skull']))]; z_ = np.load(H / 'fine.npz'); LO['Skull'] = z_['v'], z_['f']      # the accepted skull, finer at two outlines
# the jaw stands a little open, about its joint
a = np.radians(K['open']); J_ = np.array(K['joint']); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
def opened(v, w=1.): return v + ((v - J_) @ R.T + J_ - v) * np.reshape(w, (-1, 1) if np.ndim(w) else ())
for D_ in (HI, LO):
    for name in ('Jaw', 'Teeth.low'): D_[name] = (opened(D_[name][0]), D_[name][1])
V = opened(V, mouth_w)
# the dark behind the last molars: one sheet across the back of the mouth from jaw branch to jaw branch, its edges in the bone, so far back that the branches hide it from the side; it hangs on the jaw and has a front and a back (two triangles each, the middle pair of corners is not used)
def inner(sd, y, z):
    """x of the inner face of the jaw branch on the side sd at (y, z)"""
    t = LO['Jaw'][0][LO['Jaw'][1]]; a = t[:, :, 1:]; e1, e2 = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; q = np.array([y, z]) - a[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-14, 1e-14, d); u_ = (q[:, 0] * e2[:, 1] - q[:, 1] * e2[:, 0]) / d; v_ = (e1[:, 0] * q[:, 1] - e1[:, 1] * q[:, 0]) / d; k = (u_ >= 0) & (v_ >= 0) & (u_ + v_ <= 1); x = (t[k, 0, 0] + u_[k] * (t[k, 1, 0] - t[k, 0, 0]) + v_[k] * (t[k, 2, 0] - t[k, 0, 0])) * sd; x = x[x > 0]; return sd * x.min()
SH = np.array([[inner(sd, y, z) + sd * i, y, z] for y, z, i in M['sheet'] for sd in (-1, 1)]); print('sheet', (SH * 1000).round(1).tolist()); F = np.vstack([F, len(V) + np.array([[0, 1, 5], [0, 5, 4], [0, 5, 1], [0, 4, 5]])]); V = np.vstack([V, SH]); mouth_w = np.r_[mouth_w, np.ones(len(SH))]
n_ = np.cross(V[F[-4, 1]] - V[F[-4, 0]], V[F[-4, 2]] - V[F[-4, 0]]); assert n_[1] < 0, 'the sheet looks backwards'; LO['Dark.mouth'] = HI['Dark.mouth'] = (V, F)
ORDER = ['Teeth.up', 'Eye.L', 'Eye.R', 'Teeth.low', None, 'Dark.mouth', 'Skull', 'Jaw']; b = dict(np.load(W / 'before_head/frozen/body.npz')); hp = b['part'] < 8; JN = list(b['names'].astype(str)); nv, nf, npt, nw, off = [], [], [], [], int((~hp).sum()); parts = b['parts'].astype('U16').copy()
remap = np.cumsum(~hp) - 1; bf = b['f'][b['part'][b['f'][:, 0]] >= 8]
for i, n_ in enumerate(ORDER):
    parts[i] = n_ or 'None'
    if n_ is None: continue
    v, f = LO[n_]; w = np.zeros((len(v), len(JN))); jw = mouth_w if n_ == 'Dark.mouth' else float(n_ in ('Jaw', 'Teeth.low')); w[:, JN.index('Jaw')] = jw; w[:, JN.index('Head')] = 1 - w[:, JN.index('Jaw')]; nv.append(v); nf.append(np.asarray(f) + off); off += len(v); npt.append(np.full(len(v), i)); nw.append(w)
cr = b['crease'].copy(); cr[3] = cr[0]; b.update(v=np.concatenate([b['v'][~hp]] + nv), f=np.concatenate([remap[bf]] + nf), part=np.concatenate([b['part'][~hp]] + npt), w=np.concatenate([b['w'][~hp]] + nw), parts=parts, crease=cr); np.savez(H / 'body.npz', **b)
out = dict(names=np.array([n_ for n_ in ORDER if n_])); [out.update({f'{n_}|hv': HI[n_][0].astype('f4'), f'{n_}|hf': HI[n_][1].astype('i4'), f'{n_}|lv': LO[n_][0], f'{n_}|lf': np.asarray(LO[n_][1])}) for n_ in out['names']]; np.savez(H / 's_skull.npz', **out)
cnt = {n_: len(LO[n_][1]) for n_ in out['names']}; tot = len(b['f']); print('head', sum(cnt.values()), cnt, 'whole body', tot, 'TOO MANY' if tot > 12000 else ''); at = np.array([0, O0[1], 1.466])
hv, hf = join([HI[n_] for n_ in out['names'] if n_ != 'Dark.mouth']); np.savez(H / 'v_high.npz', v=hv, f=hf, at=at, scale=.187); lv, lf = join([LO[n_] for n_ in out['names']]); np.savez(H / 'v_low.npz', v=lv, f=lf, at=at, scale=.187); print('low box', lv.min(0).round(4), lv.max(0).round(4)); k = np.char.startswith(parts[b['part'][b['f'][:, 0]]], 'Neck') | (b['part'][b['f'][:, 0]] < 8); np.savez(H / 'v_neck.npz', v=b['v'], f=b['f'][k], at=at + [0, .01, -.03], scale=.24)
