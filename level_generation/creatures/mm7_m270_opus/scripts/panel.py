"""The panel's extra questions, every frame of every clip (gate.py has the rest): head and crown in collar, plates and wings, arms and knees in skirt and plates, fingers in the shaft,
sideways bend of the wrists on the staff, radius and ulna two bones, heel and ball steps, clip ends against Standing on the skinned surface. panel.py [clip ...]"""
import sys
import numpy as np
import gate as G
from gate import Set, depth, wound, pose, c, ix, W, V, FORE, HAND, TRUNK, WALL, CLO, LEG, SHELL, B3
from concurrent.futures import ProcessPoolExecutor
COL = Set('Trim.neck', 'Plate'); LOWP = Set('Tier', 'Belt', 'Knot', 'Trim.arch'); PTS = {k: Set(*v) for k, v in dict(jaw=('Jaw', 'Teeth.low'), skull=('Skull', 'Teeth.up', 'Cheek'), crown=('Crown', 'Pearl'), coif=('Coif', 'Dome')).items()}; RAD = {s: Set(f'Bone.radius.{s}') for s in 'LR'}; ULN = {s: Set(f'Bone.ulna.{s}') for s in 'LR'}; HUM = {s: Set(f'Bone.humerus.{s}') for s in 'LR'}; FL, HE = np.array([0, -.108, -.076]), np.array([0, .056, -.076]); BR = G.BR
def one(cl):
    n = len(c[cl + '|R']); R, p = c[cl + '|R'], c[cl + '|p']; w = {}
    def rec(k, f, d): w[k] = max(w.get(k, (0, 0)), (round(d * 1000, 1), f))
    for f in range(n):
        X = pose(cl, f)
        for k, S in PTS.items():
            for nm, T in (('collar and breast', COL), ('lower plates', LOWP)): rec(f'{k} > {nm}', f, depth(X[S.v], T, X, .05)[0])
            for s in 'LR': rec(f'{k} > wing', f, wound(None, WALL[s], X, depth(X[S.v], WALL[s], X, .04))[0]); rec(f'arm {s} > {k}', f, depth(np.r_[X[FORE[s].v], X[HAND[s].v]], S, X, .05)[0]) if k != 'coif' else None
        for s in 'LR':
            rec('cuff > skirt', f, depth(X[SHELL[s].v], CLO, X, .05)[0]); rec('hand > skirt', f, depth(X[HAND[s].v], CLO, X, .05)[0]); rec('leg > lower plates', f, depth(X[LEG[s].v], LOWP, X, .05)[0]); rec('upper arm > breast', f, depth(X[HUM[s].v], COL, X, .05)[0]); e_, h_ = p[f, ix[f'B_{s}_Forearm']], p[f, ix[f'B_{s}_Hand']]; al = (X[RAD[s].v] - e_) @ (h_ - e_) / ((h_ - e_) @ (h_ - e_)); rec('radius > ulna, seen part', f, depth(X[RAD[s].v][al < .42], ULN[s], X, .03)[0]); rec('radius > ulna, in the cuff', f, depth(X[RAD[s].v][al >= .42], ULN[s], X, .03)[0])
            q = (X[HAND[s].v] - p[f, ix['Staff']]) @ R[f, ix['Staff']]; m = (q[:, 1] < .30) & (q[:, 1] > -1.0); r = np.hypot(q[:, 0], q[:, 2]); rec(f'fingers {s} > shaft', f, max(.0170 - r[m].min(), 0) if m.any() else 0)
    info = {}
    for s in 'LR':
        h = np.einsum('nab,na->nb', R[:, ix[f'B_{s}_Hand']], -R[:, ix[f'B_{s}_Forearm'], :, 0]); d = np.linalg.norm(np.cross(p[:, ix[f'B_{s}_Hand']] - p[:, ix['Staff']], R[:, ix['Staff'], :, 1]), axis=1) < .09; side, flex = np.degrees(np.arctan2(h[:, 1], -h[:, 0])), np.degrees(np.arctan2(h[:, 2], -h[:, 0])); d &= cl not in ('Death', 'Dead')
        if d.any(): info[f'wrist {s} on the staff, sideways'] = (round(side[d].min()), round(side[d].max())); info[f'wrist {s} flex'] = (round(flex[d].min()), round(flex[d].max()))
        a = ix[f'B_{s}_Foot']; A = np.einsum('nab,cb->nac', R[:, a], BR[a]); st = lambda o: np.linalg.norm(np.diff(p[:, a] + A @ o, axis=0), axis=1) * 1000; info[f'heel, ball {s} mm/frame'] = (round(st(HE).max()), round(st(FL).max()))
        rd = [np.linalg.norm(p[f, ix[f'B_{s}_Hand']] - p[f, ix[f'B_{s}_Forearm']]) for f in range(n)]
    S0 = pose('Standing', 0)
    if cl in ('Attack', 'Hit', 'Fidget', 'Death'): info['off Standing mm start, end'] = [round(float(np.linalg.norm(pose(cl, f) - S0, axis=1).max() * 1000), 1) for f in ((0,) if cl == 'Death' else (0, -1))]
    if cl in ('Standing', 'Walking', 'Jog'): info['loop gap mm'] = round(float(np.linalg.norm(pose(cl, 0) - pose(cl, -1), axis=1).max() * 1000), 1)
    sk = [ix[x] for x in ix if x.startswith('Skirt')]; tr = np.einsum('njab,njab->nj', R[1:, sk], R[:-1, sk]); info['strip turn deg/frame'] = round(float(np.degrees(np.arccos(np.clip((tr - 1) / 2, -1, 1))).max()))
    return cl, w, info
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex:
        for cl, w, info in ex.map(one, sys.argv[1:] or ['Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead']): print(cl, {k: v for k, v in sorted(w.items(), key=lambda x: -x[1][0]) if v[0] > .5}); print('    ', info, flush=True)
