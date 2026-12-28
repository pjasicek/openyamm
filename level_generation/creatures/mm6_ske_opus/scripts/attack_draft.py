"""First draft of his blow on the stick skeleton (work/attack_draft.json): wind-up of one donor, blow of another take of the same performer, his own stand at both ends,
hips, weight and the step laid on by hand (at least as much as in the attack the user accepted). -> work/film/proxy_Draft.glb with the drafts, the shortlist and his stand."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M, audition as A
from scipy.interpolate import PchipInterpolator as PC
from proxy import IX
def draft(c):
    n = c['n'] + 1; t = np.arange(n) / 30; S = M.rep(M.stand(), n); take = lambda q: M.own(T.solve(T.donor(q['key'], q['clip'], times=PC(q['t'], q['s'])(t)))); W, B = take(c['wind']), take(c['blow']); D = M.mix(W, B, M.ease(t, *c['cross'])); D = M.mix(S, D, M.ease(t, *c['in']) * (1 - M.ease(t, *c['out'])))
    k = c.get('hips', [[0, 0], [.10, -2], [.34, -20], [.42, -19], [.58, 17], [.72, 20], [1.0, 12], [1.35, 0], [1.6, 0]]); yaw = PC(*zip(*k))(t); f = lambda q: PC(*zip(*q))(t)
    lean = f(c.get('lean', [[0, 0], [.34, -3], [.58, 9], [.75, 10], [1.3, 0], [1.6, 0]])); D['pel'] = M.Ro.from_euler('xz', np.c_[lean, yaw], degrees=True).as_matrix()
    fwd = f(c.get('fwd', [[0, 0], [.32, -.050], [.42, -.030], [.60, .115], [.76, .125], [1.05, .06], [1.4, 0], [1.6, 0]])); dn = f(c.get('down', [[0, 0], [.30, .015], [.42, .005], [.60, .050], [.74, .058], [1.05, .03], [1.4, 0], [1.6, 0]])); sd = f(c.get('side', [[0, 0], [.32, -.035], [.60, .030], [.8, .035], [1.35, 0], [1.6, 0]]))
    hip = np.c_[sd, -fwd, .838 - dn]
    for s, q in (('L', 1), ('R', -1)): D['th' + s] = hip + np.einsum('fab,b->fa', D['pel'], np.array([q * T.X.HIPW, 0, 0]))
    st = c.get('step', [.36, .54, .17, .06, 1.02, 1.34]); a, b, L, up, r0, r1 = st; go, bk = M.ease(t, a, b), M.ease(t, r0, r1); step = L * (go - bk); lift = up * np.sin(np.pi * go) + .045 * np.sin(np.pi * bk); fL = S['foL'] + np.c_[0 * t, -step, lift]; pit = np.radians(10) * np.sin(np.pi * np.clip(go * 1.15, 0, 1)); D['foL'] = fL; D['toL'] = fL + (S['toL'] - S['foL']) + np.c_[0 * t, 0 * t, .13 * np.sin(pit)]
    heel = np.radians(24) * M.bump(t, .46, .62, .95, 1.25); piv = S['toR']; v = S['foR'] - piv; ax = np.cross([0, 0, 1.], T.nz(S['toR'] - S['foR'])[0] * [1, 1, 0]); ax /= np.linalg.norm(ax); D['foR'] = piv + M.Ro.from_rotvec(heel[:, None] * ax).apply(v); D['toR'] = piv
    for s, q in (('L', 1), ('R', -1)): D['ca' + s] = (D['th' + s] + D['fo' + s]) / 2 + np.array([q * .06, -.12, 0]) + (S['ca' + s] - (S['th' + s] + S['fo' + s]) / 2) * [1, 0, 0]
    return T.solve(D)
if __name__ == '__main__':
    J = json.loads((P / 'work/audition.json').read_text())['Attack']; c = json.loads((P / 'work/attack_draft.json').read_text()); out, hits = {}, {}
    x = T.solve(M.rep(M.stand(), 2)); out['stand'] = (x['R'], x['p']); hits['stand'] = 0
    for name, e in [('draft', None)] + [(k, J[k]) for k in ('0 installed', 'A', 'B', 'O', 'G')]:
        q = draft(c) if e is None else T.take(*e[:5]); hits[name] = A.numbers(name, q, c['hit'] / 30 if e is None else e[5]); p = q['p'].copy()
        if e is not None: p[..., :2] -= (p[0, IX['LeftFoot'], :2] + p[0, IX['RightFoot'], :2]) / 2
        out[name] = (q['R'], p)
        if e is None:
            b = q['R'][:, IX['Sword'], :, 1]; tip = q['tip']; sp = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1)] * 30; print('  f    s  tip x fwd z   speed  | hand x fwd z | blade side fwd up'); h = q['p'][:, IX['RightHand']]
            for i in range(0, len(tip)): print(f'{i:3d} {i / 30:5.2f} {tip[i, 0]:6.2f}{-tip[i, 1]:6.2f}{tip[i, 2]:6.2f} {sp[i]:6.1f} | {h[i, 0]:5.2f} {-h[i, 1]:5.2f} {h[i, 2]:5.2f} | {b[i, 0]:5.2f} {-b[i, 1]:5.2f} {b[i, 2]:5.2f}')
    A.write('Draft', out); (P / 'work/film/hits_Draft.json').write_text(json.dumps(hits))
