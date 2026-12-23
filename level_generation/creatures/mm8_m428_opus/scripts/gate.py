"""Real-mesh tests on every frame: gate.py [clip ...]. Dagger, hands, flounces and sleeves against the rest, legs against the skirts,
hair against the body, underskirt through overskirt, everything against the floor; wrist angles, jumps, dagger tip speed."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = [x for x in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; PT = np.array([str(x) for x in g['parts']]); V, W, T = g['v'], g['w'], g['f']; part = PT[g['part']]; fp = part[T[:, 0]]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(P.parents[0] / 'mm8_m424_opus/export/mm8_m424_dagger_opus.glb')); dg = max((x for x in bpy.data.objects if x.type == 'MESH'), key=lambda x: len(x.data.polygons)); cv = np.array([(dg.matrix_world @ v.co)[:] for v in dg.data.vertices]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T; dg.data.calc_loop_triangles(); CT = np.array([t.vertices[:] for t in dg.data.loop_triangles])
OUTER = ~np.char.endswith(fp, '_in')      # a lining faces inwards: hair beside its edge is not inside anything
NECK = V[T][:, :, 2].max(1) < 1.53
st = lambda *k: np.char.startswith(fp, k[0]) if len(k) == 1 else np.any([np.char.startswith(fp, x) for x in k], 0)
SK = np.isin(fp, ('Overskirt', 'Underskirt')); LEG = st('Leg', 'Shoe', 'Sole', 'Heel'); HAIRT = st('Hair_back', 'Hair_lock'); armR, armL = (st('Hand.' + s, 'Flounce.' + s, 'Sleeve.' + s, 'Armband.' + s) for s in 'RL'); TOR = st('Bodice', 'Chemise', 'Belt', 'Buckle'); HEAD = st('Skin', 'Hair', 'Eye') ; SCB = st('Scab')
low = lambda s: W[:, [ix[f'B_{s}_{x}'] for x in ('Forearm', 'ForearmTwist', 'Hand')] + ([ix[x] for x in N if x.startswith('B_L_Finger')] if s == 'L' else [])].sum(1)[T].min(1) > .5
slv = {s: (st('Sleeve.' + s) & low(s)) for s in 'RL'}
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
WORST = [-1]
def depth(tr, X, far=.12):
    m = 0; WORST[0] = -1
    for i, x in enumerate(X):
        h = tr.find_nearest(Vector(x), far)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0 and h[3] > m: m = h[3]; WORST[0] = i
    return m
def hits(name, X, F, tr, f, out, lim=0):
    o = tr.overlap(tree(X, F))
    if o:
        u_ = np.unique(F[[j for _, j in o]]); d = depth(tr, X[u_]) * 1000; i_ = u_[WORST[0]]
        if d >= lim: out.setdefault(name, []).append((f, round(d), '' if len(X) != len(V) else f'{part[i_]} rest {np.round(V[i_], 2).tolist()}'))
ref = g['R'][ix['B_R_Forearm']].T @ g['R'][ix['B_R_Hand']]; step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
for k in a or sorted({x.split('|')[0] for x in c.files} - {'Dead'}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); out = {}; tips = []; fl = {}
    rel = np.einsum('ji,fjk->fik', ref, R[:, ix['B_R_Forearm']].transpose(0, 2, 1) @ R[:, ix['B_R_Hand']]); q = np.array([Matrix(r).to_quaternion()[:] for r in rel]); q[q[:, 0] < 0] *= -1; tw = np.degrees(2 * np.arctan2(q[:, 1], q[:, 0])); up = np.degrees(np.arctan2(rel[:, 1, 0], rel[:, 0, 0])); side = np.degrees(np.arctan2(-rel[:, 2, 0], np.hypot(rel[:, 0, 0], rel[:, 1, 0])))
    for f in range(len(R)):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; D = cv @ R[f, ix['Dagger']].T + p[f, ix['Dagger']]; tips.append(D[cv[:, 1].argmax()]); body = tree(X, T[~armR & ~HAIRT & ~LEG & ~SCB]); bl = tree(X, T[~armL & ~HAIRT & ~LEG & ~SCB])
        hits('dagger in body/dress', D, CT, body, f, out); hits('dagger in left arm', D, CT, tree(X, T[armL]), f, out); hits('dagger in hair', D, CT, tree(X, T[HAIRT]), f, out); hits('dagger in own sleeve', D, CT, tree(X, T[armR & ~st('Hand.R')]), f, out)
        hits('right hand', X, T[st('Hand.R')], body, f, out); hits('left hand', X, T[st('Hand.L')], bl, f, out); hits('left hand in hair', X, T[st('Hand.L')], tree(X, T[HAIRT]), f, out, 4)
        for s, tr in (('R', body), ('L', bl)): hits(f'flounce/sleeve {s}', X, T[st('Flounce.' + s) | slv[s]], tr, f, out, 6)
        hits('scabbard in dress', X, T[st('Scabbard', 'Scab_tip')], tree(X, T[SK]), f, out, 6); hits('hair in body', X, T[HAIRT], tree(X, T[(TOR | st('Strap') | (st('Skin') & NECK)) & OUTER]), f, out, 8); hits('hair in sleeves', X, T[HAIRT], tree(X, T[st('Sleeve', 'Armband') & OUTER]), f, out, 8)
        # legs through the cloth: from each leg vertex above the hem the way out must meet the skirt
        sk = tree(X, T[SK]); m = 0; pe = p[f, 0]; lv = X[np.unique(T[LEG])]; mid = X[np.unique(T[LEG])].mean(0) * .5 + pe * .5; hem = np.percentile(X[np.unique(T[st('Underskirt')])][:, 2], 3)
        for x in lv:
            if x[2] < hem + .06 or k == 'Death': continue
            r = Vector((x[0] - mid[0], x[1] - mid[1], 0)).normalized()
            if sk.ray_cast(Vector(x), r, 1.)[0] is None:
                h = sk.ray_cast(Vector(x), -r, .3)
                if h[0] is not None: m = max(m, h[3])
        if m > .004: out.setdefault('leg outside the skirt', []).append((f, round(m * 1000)))
        ax_ = Vector(R[f, 0][:, 0]); uo = np.concatenate([X[np.unique(T[fp == 'Underskirt'])], X[T[fp == 'Underskirt']].mean(1)]); ov = tree(X, T[fp == 'Overskirt']); m = 0
        for x in uo:
            r = Vector(x - pe); r = (r - ax_ * r.dot(ax_)).normalized(); h = ov.ray_cast(Vector(x), -r, .06)
            if h[0] is not None and h[1].dot(r) > .3: m = max(m, h[3])
        if m > .004: out.setdefault('underskirt through overskirt', []).append((f, round(m * 1000)))
        for n in PT:
            z = X[part == n][:, 2].min()
            if z < -.004: fl.setdefault(n, []).append((f, round(-z * 1000)))
        z = D[:, 2].min()
        if z < -.002: fl.setdefault('DAGGER', []).append((f, round(-z * 1000)))
    tips = np.array(tips); sp = np.linalg.norm(np.diff(tips, axis=0), axis=1) * 30; print(f'== {k} ({len(R)} frames) wrist: up/down {up.min():.0f}..{up.max():.0f}, sideways {side.min():.0f}..{side.max():.0f}, twist {tw.min():.0f}..{tw.max():.0f}; hand turns up to {max(step(R[:, ix["B_R_Hand"]]), default=0):.0f} deg/frame (against forearm {max(step(rel), default=0):.0f}); left hand {max(step(R[:, ix["B_L_Hand"]]), default=0):.0f}; tip speed peak {sp.max() if len(sp) else 0:.1f} m/s at frame {sp.argmax() + .5 if len(sp) else 0}, furthest forward at frame {tips[:, 1].argmin()} y {tips[:, 1].min():.2f} z {tips[tips[:, 1].argmin(), 2]:.2f}')
    for n, L in out.items(): w = max(L, key=lambda z: z[1]); print(f'   {n}: {len(L)} frames ({L[0][0]}..{L[-1][0]}), worst {w[1]} mm at frame {w[0]} {w[2] if len(w) > 2 else ""}')
    for n, L in fl.items(): w = max(L, key=lambda z: z[1]); print(f'   FLOOR {n}: {len(L)} frames, worst {w[1]} mm at frame {w[0]}')
    if not out and not fl: print('   clean')
