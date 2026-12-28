"""What the first review panel found on mm7_m398, measured here on the real final mesh in every frame: cloth out over the layer that covers it, parts that cut each other, bow roll, arm spin, feet, first frames, fingers on the grip, floor. panel.py [clip ...]"""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); g = np.load(P / 'work/frozen/rig.npz'); V, F, W, B, BR = g['v'], g['f'], g['w'], g['pos'], g['R']; NM = [str(x) for x in g['names']]; IX = {n: i for i, n in enumerate(NM)}
PN = np.array([str(x) for x in g['parts']])[g['part']]; AR = IX['Arrow']; CL = sys.argv[1:] or ['Standing', 'Walk', 'Run', 'Attack', 'Hit', 'Death', 'Fidget']
unit = lambda x: x / (np.linalg.norm(x, axis=-1, keepdims=True) + 1e-12); fs = lambda *n: F[[any(p.startswith(q) for q in n) for p in PN]]
def skin(R, p, s):
    M = np.einsum('njab,jcb->njac', R, BR); T = p - np.einsum('njab,jb->nja', M, B); q = np.zeros((len(R), len(V), 3))
    for j in range(len(NM)):
        m = np.nonzero(W[:, j] > 0)[0]
        if len(m): q[:, m] += W[m, j][None, :, None] * (np.einsum('nab,vb->nva', M[:, j], V[m]) + T[:, j][:, None])
    a = W[:, AR] == 1; o = p[:, AR][:, None]; q[:, a] = o + s[:, None, None] * (q[:, a] - o); return q
def rays(o, d, t, far):                                    # nearest hit along d and the triangle, inf where none
    a, e1, e2 = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; h = np.cross(d[:, None], e2[None]); det = (h * e1).sum(-1); ok = np.abs(det) > 1e-14; iv = 1 / np.where(ok, det, 1); s = o[:, None] - a[None]; u = (s * h).sum(-1) * iv; q = np.cross(s, e1[None]); w = (d[:, None] * q).sum(-1) * iv; k = (e2[None] * q).sum(-1) * iv
    k = np.where(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (k > 0) & (k < far), k, np.inf); i = k.argmin(1); return k[np.arange(len(o)), i], i
def cross(v, fa, fb):                                      # edges of a through triangles of b: longest piece on the short side, mm, and where
    best = (0., None, 0)
    for x, y in ((fa, fb), (fb, fa)):
        e = np.unique(np.sort(np.concatenate([x[:, [0, 1]], x[:, [1, 2]], x[:, [2, 0]]]), 1), axis=0); a, b = v[e[:, 0]], v[e[:, 1]]; t = v[y]; lo, hi = np.maximum(np.minimum(a, b).min(0), t.min((0, 1))), np.minimum(np.maximum(a, b).max(0), t.max((0, 1)))
        if (lo > hi).any(): return best
        k = ((np.maximum(a, b) >= lo) & (np.minimum(a, b) <= hi)).all(1); a, b = a[k], b[k]; t = t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)]
        if not len(a) or not len(t): continue
        L = np.linalg.norm(b - a, axis=1); d = (b - a) / L[:, None]; h, _ = rays(a, d, t, 9.); m = h < L
        if m.any(): c = np.minimum(h[m], L[m] - h[m]) * 1000; i = c.argmax(); best = max(best, (c[i], a[m][i] + d[m][i] * h[m][i], int(m.sum())), key=lambda z: z[0])
    return best
OVER = [('Belt.band', ('Coat.body', 'Coat.skirt')), ('Coat.skirt', ('Breeches',)), ('Coat.body', ('Bone.ribs', 'Bone.blade', 'Bone.spine', 'Bone.breast')), ('Mail.coif', ('Coat.body', 'Skull', 'Jaw')), ('Boot.shaft', ('Breeches',)), ('Band', ('Breeches',)), ('Breeches', ('Bone.femur', 'Bone.patella')), ('Glove.arm', ('Bone.humerus.R',)), ('Belt.ankle', ('Boot', 'Shoe'))]
CUT = [('Bone.humerus.L', 'Coat'), ('Bone.humerus.L', 'Mail'), ('Bone.humerus.R', 'Coat'), ('Bone.humerus.R', 'Mail'), ('Glove', 'Coat'), ('Glove', 'Mail'), ('Glove', 'Skull'), ('Glove', 'Breeches'), ('Glove', 'Bone.ulna.L'), ('Glove.hand', 'Bow.Riser'), ('Bone.ulna.L', 'Coat'), ('Bone.radius.L', 'Coat'), ('Bone.humerus.R', 'Glove.hand'), ('Bow', 'Coat'), ('Bow', 'Mail'), ('Bow', 'Skull'), ('Bow', 'Breeches'), ('Bow', 'Boot'), ('Bow', 'Bone.tibia'), ('Bow', 'Bone.instep'), ('Bow.String', 'Bone.ulna'), ('Bow.String', 'Bone.radius'), ('Bow.Riser', 'Bone.wrist'), ('Bow.Spare', 'Bow.Riser'), ('Boot', 'Bone.tibia'), ('Shoe', 'Bone.instep'), ('Breeches.L', 'Breeches.R'), ('Breeches.L', 'Bone.tibia'), ('Breeches.R', 'Coat.skirt'), ('Breeches.L', 'Coat.skirt'), ('Coat.skirt', 'Boot'), ('Bone.finger', 'Bow.Riser'), ('Bone.finger', 'Bow.Ring'), ('Bone.finger', 'Bow.String'), ('Skull', 'Mail'), ('Jaw', 'Mail')]
ang = lambda A: np.degrees(np.arccos(np.clip((np.einsum('nab,nab->n', A[1:], A[:-1]) - 1) / 2, -1, 1)))
seq = lambda l: f'{len(l)} frames {l[0]}-{l[-1]}'
def main():
    S = np.load(P / 'work/fin_Standing.npz'); v0 = skin(S['R'][:1], S['p'][:1], S['s'][:1])[0]
    for c in CL:
        d = np.load(P / f'work/fin_{c}.npz'); R, p, s = d['R'], d['p'], d['s']; n = len(R); v = skin(R, p, s); print(f'\n== {c} {n} frames'); ts = v[:, F]; fn = unit(np.cross(ts[:, :, 1] - ts[:, :, 0], ts[:, :, 2] - ts[:, :, 0]))
        for o, inn in OVER:
            mo = np.array([q.startswith(o) for q in PN]); fi = fs(*inn); vi = np.unique(fi); r = []
            for f in range(n):
                nv = np.zeros((len(V), 3)); mi = np.array([any(q.startswith(z) for z in inn) for q in PN]); np.add.at(nv, F[mi].ravel(), np.repeat(fn[f][mi], 3, 0)); nv = unit(nv[vi]); t = ts[f][mo]; x = v[f, vi]; k = ((x > t.min((0, 1)) - .03) & (x < t.max((0, 1)) + .03)).all(1)
                if not k.any(): continue
                h, i = rays(x[k], -nv[k], t, .035); ok = np.isfinite(h) & (h > .001) & ((fn[f][mo][i] * nv[k]).sum(1) > .3); ok = ok & ((unit((V[vi][k] - [-.085, 0, 0])[:, :2]) * unit((V[F[mo][i]].mean(1) - [-.085, 0, 0])[:, :2])).sum(1) > .3) if o == 'Boot.shaft' else ok; r.append((h[ok].max() * 1000 if ok.any() else 0, ok.sum(), f, x[k][np.where(ok, h, 0).argmax()].round(2).tolist()))
            b = max(r, key=lambda z: z[0]) if r else (0,)
            if b[0] > 1: print(f'  {"/".join(inn)} out over {o}: {b[0]:.0f} mm, {b[1]} points, frame {b[2]} at {b[3]}; {seq([z[2] for z in r if z[0] > 1])}')
        for a, b in CUT:
            fa, fb = fs(a), fs(b); b0 = cross(v0, fa, fb); r = [cross(v[f], fa, fb) for f in range(n)]; m = max(range(n), key=lambda f: r[f][0]); hit = [f for f in range(n) if r[f][0] > max(2, b0[0] + 1)]
            if hit: print(f'  {a} cuts {b}: {r[m][0]:.0f} mm (stand {b0[0]:.0f}), {r[m][2]} edges, frame {m} at {np.round(r[m][1], 2).tolist()}; {seq(hit)}')
        b = R[:, IX['Bow']]; q = np.einsum('nba,nbc->nac', b[:-1], b[1:]); roll = np.degrees(np.arctan2(q[:, 1, 0] - q[:, 0, 1], q[:, 0, 0] + q[:, 1, 1])); print('  bow roll per frame', np.round(roll).astype(int).tolist(), 'sum', np.round(np.cumsum(roll)[[0, n // 4, n // 2, -1]]).tolist())
        for sd in 'LR':
            u = R[:, IX[f'B_{sd}_UpperArm']]; q = np.einsum('nba,nbc->nac', u[:-1], u[1:]); ax = unit(B[IX[f'B_{sd}_Forearm']] - B[IX[f'B_{sd}_UpperArm']]) @ BR[IX[f'B_{sd}_UpperArm']]; dr = np.einsum('nab,b->na', u, ax); sw = np.degrees(np.arccos(np.clip((dr[1:] * dr[:-1]).sum(1), -1, 1))); rv = np.stack([q[:, 2, 1] - q[:, 1, 2], q[:, 0, 2] - q[:, 2, 0], q[:, 1, 0] - q[:, 0, 1]], 1) / 2 @ ax; sp = np.degrees(np.arcsin(np.clip(rv, -1, 1)))
            if np.abs(sp).max() > 20: print(f'  upper arm {sd}: spin', np.round(sp).astype(int).tolist(), 'swing', np.round(sw).astype(int).tolist())
        z = v[..., 2] * 1000; lows = {k: z[:, np.unique(fs(*k.split('+')))].min(1) for k in ('Coat', 'Skull+Mail', 'Bone.humerus+Bone.ulna+Bone.radius', 'Bone.finger+Bone.wrist+Bone.meta', 'Glove', 'Breeches', 'Boot+Shoe', 'Bone.tarsus+Bone.toe+Bone.instep', 'Bow')}; print('  lowest mm (frame), last frame:', {k: (round(float(x.min())), int(x.argmin()), round(float(x[-1]))) for k, x in lows.items()})
        e = np.linalg.norm(v[0] - v0, axis=1) * 1000; w = e[W[:, AR] == 0].argmax(); print(f'  first frame against the stand: {e[W[:, AR] == 0].max():.1f} mm')
        if c in ('Walk', 'Run'):
            for sd in 'LR':
                for j in ('Foot', 'Toe0'): y = -p[:, IX[f'B_{sd}_{j}'], 1] * 1000; st = {'Walk': 1360, 'Run': 2340}[c] / (n - 1); print(f'  {sd} {j} forward over the ground per frame', np.round(np.diff(y) + st).astype(int).tolist())
        hb = np.einsum('nba,nvb->nva', R[:, IX['Bow']], v - p[:, IX['Bow']][:, None]); gt = hb[0][fs('Bow.Grip')]; out = {}
        for k in range(5):
            u = np.unique(fs(*[f'Bone.finger{k}{m}.L' for m in range(3)])); q = [np.linalg.norm(hb[f, u][:, None] - gt.mean(1)[None], axis=2).min() * 1000 for f in range(0, n, 3)]; out[k] = (round(min(q)), round(max(q)))
        print('  L fingers to the middle of the nearest grip face, mm (min, max over the clip):', out)
main()
