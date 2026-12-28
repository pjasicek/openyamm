"""Hit, fidget and stand on the stick skeleton, all from and back to his own stand over planted feet. Hit after the six native frames (keys), fidget from a donor's trunk and arms (work/idle.json), stand a slow sway."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M, gaits as GA
from moves import Ro, ease, curve, path
from death import keyed
from proxy import IX, POS, HIPW
HIT = dict(HIP=[[0, 0, 0, .838], [.10, .0, -.045, .810], [.20, .0, -.055, .790], [.34, .0, -.040, .798], [.52, 0, -.012, .826], [.75, 0, 0, .838]],
 PEL=[[0, 0, 0, 0], [.10, -7, 1, 3], [.20, -9, 2, 4], [.38, -5, 1, 2], [.60, 0, 0, 0], [.75, 0, 0, 0]], CHE=[[0, -2, 0, 0], [.09, -18, 2, -8], [.18, -25, 3, -10], [.32, -19, 2, -5], [.48, 2, -1, 3], [.62, 1, 0, 1], [.75, -2, 0, 0]],
 HEA=[[0, 1, 0, 0], [.07, -8, 2, -4], [.16, -38, 4, -10], [.28, -34, 3, -8], [.44, -6, 0, 0], [.56, 6, 0, 2], [.75, 1, 0, 0]], JAW=[[0, 0], [.06, 8], [.16, 24], [.32, 20], [.50, 4], [.75, 0]],
 HR=[[.10, -.50, .02, .96], [.20, -.50, .06, 1.00], [.34, -.49, .06, .98], [.75, -.48, -.10, .94]], PR=[[0, .1, -.6, -.8], [.75, .1, -.6, -.8]], BL=[[.10, -.02, .30, .95], [.20, .12, .22, .97], [.34, .14, .36, .92], [.75, -.30, .90, .2]],
 HL=[[.10, .40, .10, 1.10], [.20, .37, .08, 1.21], [.34, .39, .10, 1.18], [.75, .30, .24, 1.02]], PL=[[0, .6, -.1, -.8], [.75, .6, -.1, -.8]])
def hit(): t = np.arange(24) / 30; q = keyed(HIT, 24, ease(t, 0, .20) * (1 - ease(t, .28, .70)), False); return ends(q)
def ends(q): return M.settle(q, 3, 6, 11)
def legs(D, S, hip, pel):
    D['pel'] = pel
    for c, g in (('L', 1), ('R', -1)): D['th' + c] = hip + np.einsum('fab,b->fa', pel, np.array([g * HIPW, 0, 0])); D['ca' + c] = (D['th' + c] + S['fo' + c]) / 2 + S['ca' + c] - (S['th' + c] + S['fo' + c]) / 2; D['fo' + c], D['to' + c] = S['fo' + c], S['to' + c]
    return D
def carry(O, D, che):
    d = che @ np.swapaxes(D['che'], 1, 2); piv = (D['clL'] + D['clR']) / 2; O['che'] = che
    for k in M.UP[3:]: O[k] = np.einsum('fab,fb->fa', d, D[k]) if k in M.VEC else np.einsum('fab,fb->fa', d, D[k] - piv) + piv
    return O
def fidget():
    c = json.loads((P / 'work/idle.json').read_text()); n = c['n'] + 1; t = np.arange(n) / 30; S = M.rep(M.stand(), n); F = GA.soften(M.own(T.solve(T.donor(c['key'], c['clip'], times=curve(c['s'], t)))), 0); from scipy.ndimage import gaussian_filter1d
    for k in M.PTS + M.VEC: F[k] = gaussian_filter1d(F[k], 1.5, axis=0, mode='nearest')
    w = curve(c['in'], t) * c['much']; hipF = (F['thL'] + F['thR']) / 2; F = M.shift(F, M.PTS, np.array([0, 0, .838]) - hipF); y = np.radians(c['turn']); F = M.turn(F, ('pel',) + tuple(M.UP), np.repeat([[0, 0, .838]], n, 0), np.repeat([[0, 0, c['turn']]], n, 0)); D = M.mix(S, F, w); sd = curve(c['side'], t); dn = curve(c['down'], t)
    D['hea'] = Ro.from_euler('yxz', np.c_[0 * t, curve(c['headlean'], t), curve(c['headturn'], t)], degrees=True).as_matrix(); D['nec'] = D['hea']; D = legs(D, S, np.c_[sd, 0 * t, .838 - dn], Ro.from_euler('yz', np.c_[-sd * 90, sd * 60], degrees=True).as_matrix()); q = T.solve(D); m = curve(c['off'], t)[:, None]
    D = M.reach(D, q, 'R', q['p'][:, IX['RightHand']] + np.array(c['handR']) * [1, -1, 1] * m, 0.); D = M.steady(M.steady(D, 'R', 4.), 'L', 4.); D = M.even(M.relax(D, 'R'), 'R', 2.5, 0 * t + 1); w0 = M.wrist(T.solve(S), 'L')[0]; k = np.clip(w, 0, 1); D = M.setwrist(D, 'L', w0[0] * (1 - k) - 12 * k, w0[1] * (1 - k), w0[2] % 360 * (1 - k) + 180 * k); return ends(T.solve(D))
def standing(n=90):
    """three seconds: weight from one leg to the other and back, a breath's worth of chest, head and hands late"""
    t = np.arange(n + 1) / 30; p = 2 * np.pi * t / t[-1]; S = M.rep(M.stand(), n + 1); s = lambda a, k=1, o=0: a * (np.sin(k * p - o) + np.sin(o)); D = dict(S); D = legs(D, S, np.c_[s(.014), 0 * t, .838 - .005 * (1 - np.cos(2 * p)) / 2], Ro.from_euler('yz', np.c_[s(1.0), s(.8)], degrees=True).as_matrix()); e = Ro.from_euler('yxz', np.c_[s(-1.1, 1, .35), s(.9, 2, .5), s(1.6, 1, .5)], degrees=True).as_matrix(); D = carry(D, S, e @ S['che'])
    D['hea'] = Ro.from_euler('yxz', np.c_[s(.8, 1, .9), s(1.0, 2, 1.1), s(2.2, 1, 1.0)], degrees=True).as_matrix() @ S['hea']; D['nec'] = D['hea']; q = T.solve(D)
    for c, S_, a in (('R', 'Right', (.006, .010, .010)), ('L', 'Left', (.006, .008, .012))): D = M.reach(D, q, c, q['p'][:, IX[S_ + 'Hand']] + np.c_[s(a[0], 1, 1.1), s(a[1], 1, 1.3), s(a[2], 2, 1.2)])
    D['blR'] = Ro.from_euler('xz', np.c_[s(1.8, 2, 1.5), s(1.5, 1, 1.5)], degrees=True).apply(S['blR']); D['fdR'] = S['fdR'].copy(); return T.solve(D)
if __name__ == '__main__':
    import audition as A, checks as Q
    out = {}
    for k, f in (('Hit', hit), ('Fidget', fidget), ('Standing', standing)):
        q = f(); print('==', k, f"{(len(q['R']) - 1) / 30:.2f} s"); Q.check(k, q); a = np.linalg.norm(np.diff(q['p'], 2, axis=0), axis=2) * 900; i = np.unravel_index(a.argmax(), a.shape); print(f'          hardest jerk {a.max():.0f} m/s2 at frame {i[0] + 1}, {T.NAMES[i[1]]}; ends against the stand {np.abs(q["p"][-1] - q["p"][0]).max() * 1000:.0f} mm'); out[k] = (q['R'], q['p'])
    A.write('Idle2', out); (P / 'work/film/hits_Idle2.json').write_text(json.dumps({k: 0 for k in out}))
