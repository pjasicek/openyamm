"""Real meshes on every frame: axe, hands, bracers, arms, beard and plaits, horns, skirt against everything they must not touch; wrists, jumps.
blender -b -P gate.py -- [clip ...]. Touches that already exist in the rest pose are taken off."""
import bpy, sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P = Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig.npz'); c = np.load(P / __import__('os').environ.get('CLIPS', 'work/clips.npz')); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; V, W, T = g['v'], g['w'], g['f']; pn = np.array([str(x) for x in g['parts']])[g['part']]; fp = pn[T[:, 0]]
bpy.ops.wm.read_factory_settings(use_empty=True); _ax = np.load(P / 'work/axe.npz'); cv, CT = _ax['v'], _ax['f']
b = np.array([x.split('.')[0] for x in fp]); sd = np.array(['L' if '.L' in x else 'R' if '.R' in x else '' for x in fp]); S = lambda names, s=None: np.isin(b, names) & ((sd == s) if s else True)
PL = ('Tunic', 'Belt', 'Buckle', 'Buckle_pin'); HEAD = ('HairCap', 'BandStud', 'CollarStud', 'Skin', 'Eye', 'Helm', 'Band', 'Spike', 'Knob', 'Brow'); HAIR = ('Beard', 'Moustache'); LEG = ('Leg', 'Boot', 'BootCuff', 'BootSole'); BR = ('Bracer', 'Bracer_top', 'Bracer_low')
def arm(s): return S(('Arm', 'Hand') + BR, s)
FC = V[T].mean(1); FN = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); FN /= np.linalg.norm(FN, axis=1)[:, None] + 1e-12
_h = (P / 'scripts/helpers.py').read_text(); JB = __import__('json').loads((P / 'work/body_joints.json').read_text()); SLEEVE = {s: (b == 'Tunic') & (FC[:, 0] * (1 if s == 'L' else -1) > .205) for s in 'LR'}      # the own sleeve touches its arm
shut = (b == 'Skirt') & (V[T][:, :, 2].min(1) > .57) & (np.hypot(FC[:, 0], FC[:, 1] + .03) < .165)      # closing ring, never seen
TAILW = W[:, [i for i, n in enumerate(N) if n.startswith('HairTail')]].sum(1)[T].mean(1) > .5
TESTS = []
for s, o in (('L', 'R'), ('R', 'L')):
    body = S(PL + HEAD + HAIR + LEG + ('Skirt', 'Collar', 'Hair', 'HairRings')) | arm(o)
    TESTS += [(f'hand {s}', S(('Hand',), s), body), (f'bracer {s}', S(BR, s), body), (f'arm {s}', S(('Arm',), s), body & ~SLEEVE[s])]
TESTS += [('beard', S(('Beard',)) & (FN[:, 1] < .3), S(PL + ('Collar',)) | arm('L') | arm('R')), ('tail', S(('Hair', 'HairRings')) & TAILW, S(PL + ('Collar',))), ('nape', S(('Hair', 'HairCap')) & ~TAILW & (FC[:, 1] > .10), S(('Tunic',))), ('helmet', S(('Band', 'Helm')), S(PL + ('Collar',)) | arm('L') | arm('R')), ('skirt', S(('Skirt',)) & (FC[:, 2] < .55), S(LEG) & (FC[:, 2] < .60)), ('collar', S(('Collar',)) & (FN[:, 2] > 0), S(('Tunic',))), ('belt', S(('Belt',)) & (np.abs(FC[:, 2] - .674) < .043), S(('Tunic', 'Skirt'))), ('cuffs', S(('BootCuff',)), S(('Leg',)))]
TESTS = [(n, A_ & ~shut, B_ & ~shut) for n, A_, B_ in TESTS]; AXB = ~shut & ~(S(('Hand',), 'R'))
def tree(X, F): u, i = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(X[u].tolist(), i.reshape(-1, 3).tolist())
def depth(tr, X):
    m = 0
    for x in X:
        h = tr.find_nearest(Vector(x), .10)
        if h[0] is not None and (Vector(x) - h[0]).dot(h[1]) < 0: m = max(m, h[3])
    return m
def test(X, C):
    out = {}; cache = {}
    for n, A_, B_ in TESTS:
        fb = np.nonzero(B_)[0]; tb = tree(X, T[fb]); o = tree(X, T[A_]).overlap(tb)
        if o: hit = {}; [hit.setdefault(str(fp[fb[j]]), 0) for _, j in o]; q = np.unique(T[np.nonzero(A_)[0][[i for i, _ in o]]]); own = sorted({str(fp[np.nonzero(A_)[0][i]]) for i, _ in o}); out[n] = (len(o), depth(tb, X[q]) * 1000, tuple(sorted(hit)) + (('<' + '/'.join(own) + '>',) if n in ('beard',) else ()))
    fb = np.nonzero(AXB)[0]; tb = tree(X, T[fb]); o = tree(C, CT).overlap(tb)
    if o: hit = {str(fp[fb[j]]) for _, j in o}; out['axe'] = (len(o), depth(tb, C[np.unique(CT[[i for i, _ in o]])]) * 1000, tuple(sorted(hit)))
    return out
q_ = (V[np.char.startswith(pn, 'Hand.R')] - g['pos'][ix['Axe']]) @ g['R'][ix['Axe']]; r_ = np.hypot(q_[:, 0], q_[:, 2]); i_ = (r_ < .0195) & (np.abs(q_[:, 1]) < .11); print('GRIP hand vertices', len(q_), 'inside the shaft', int(i_.sum()), 'deepest mm', round(float(max(0, .0200 - r_[np.abs(q_[:, 1]) < .11].min())) * 1000, 1), 'within 2 mm of it', int((np.abs(r_ - .0200) < .002).sum()))
sw = ix['Axe']; REST = test(V, cv @ g['R'][sw].T + g['pos'][sw]); print('rest pose touches', {k: (v[0], round(v[1], 1), v[2]) for k, v in REST.items()})
step = lambda M: np.degrees(np.arccos(np.clip((np.einsum('fab,fab->f', M[1:], M[:-1]) - 1) / 2, -1, 1)))
for k in a or sorted({x.split('|')[0] for x in c.files}):
    R, p = c[k + '|R'], c[k + '|p']; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('fjab,jb->fja', A, g['pos']); L = {}; msg = []
    for s in 'LR':
        ref = g['R'][ix[f'B_{s}_Forearm']].T @ g['R'][ix[f'B_{s}_Hand']]; q = np.einsum('ji,fjk->fik', ref, R[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ R[:, ix[f'B_{s}_Hand']]) if False else (R[:, ix[f'B_{s}_Forearm']].transpose(0, 2, 1) @ R[:, ix[f'B_{s}_Hand']]) @ ref.T
        x = -R[:, ix[f'B_{s}_Hand']][:, :, 0]; e = -R[:, ix[f'B_{s}_Forearm']][:, :, 0]; h = R[:, ix[f'B_{s}_Hand']]; loc = np.einsum('fji,fj->fi', h, e); side = np.degrees(np.arctan2(loc[:, 1], -loc[:, 0])); pal = np.degrees(np.arctan2(loc[:, 2], -loc[:, 0])); el = 180 - np.degrees(np.arccos(np.clip((-R[:, ix[f'B_{s}_UpperArm']][:, :, 0] * e).sum(1), -1, 1)))
        msg.append(f'{s}: haft/side {side.min():.0f}..{side.max():.0f} palm {pal.min():.0f}..{pal.max():.0f} hand {step(R[:, ix[f"B_{s}_Hand"]]).max():.0f} deg/f elbow {el.min():.0f}..{el.max():.0f}')
    print(f'== {k} ({len(R)} frames) ' + ' | '.join(msg) + f' | upper arm R {step(R[:, ix["B_R_UpperArm"]]).max():.0f}, head {step(R[:, ix["B_Head"]]).max():.0f} deg/f, haft start {R[0, sw][:, 1].round(2)} end {R[-1, sw][:, 1].round(2)}')
    for f in range(0, len(R), 6 if k == 'Dead' else 1):
        X = np.einsum('vj,jab,vb->va', W, A[f], V, optimize=True) + W @ t[f]; C = cv @ R[f, sw].T + p[f, sw]
        for n, v in test(X, C).items():
            r = REST.get(n, (0, 0, ()))
            if v[1] > r[1] + .5 or set(v[2]) - set(r[2]): L.setdefault(n, []).append((f, *v))
        for n, z in (('axe under floor', C[:, 2].min()), ('body under floor', X[:, 2].min())):
            if z < -.004: L.setdefault(n, []).append((f, 0, -z * 1000, (str(pn[X[:, 2].argmin()]),) if n[0] == 'b' else ()))
    for n, l in L.items(): w = max(l, key=lambda z: z[2]); print(f'   {n}: {len(l)} frames {l[0][0]}..{l[-1][0]}, worst f{w[0]} {w[2]:.0f} mm in {",".join(w[3])}; all {",".join(sorted(set(sum((list(z[3]) for z in l), []))))}')
