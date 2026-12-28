"""His blow on the stick skeleton: attack() -> solved clip (retarget.solve). One take of a sword cut gives arm, blade and free arm; hips, weight, step and the turn of the chest are laid on by hand
(at least as much as in the attack the user accepted). Donor and re-timing: work/attack.json. python3 attack.py prints the frames."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M, footline as F
from moves import Ro, ease, curve
from proxy import IX, POS, LEN, HIPW
from scipy.ndimage import gaussian_filter1d
C = json.loads((P / 'work/attack.json').read_text()); N = C['n'] + 1; HIT = C['hit']
def attack(c=C):
    t = np.arange(N) / 30; S = M.rep(M.stand(), N); tw = np.array(c.get('warp', t)); half = (t + tw) / 2; tl = np.array(c['warpleft']) if 'warpleft' in c else None; f = lambda k: curve(c[k], tl if k in ('lx', 'ly', 'lz', 'lefthand') and tl is not None else half if k in ('hips', 'hiplean') else t if k in ('side', 'fwd', 'down', 'heel') else tw);      # warp (attack_time.py): arm, chest and blade run on their own clock, equal at the hit; hips half, weight and feet not
    s = f('s'); D = M.own(T.solve(T.donor(c['key'], c['clip'], times=np.maximum(s, 0)))); w = f('in'); D0 = D; D = M.mix(S, D, w)
    ha0 = D['haR'].copy(); hip = np.c_[f('side'), -f('fwd'), .838 - f('down')]; D['pel'] = Ro.from_euler('xz', np.c_[f('hiplean'), f('hips')], degrees=True).as_matrix()
    for q, g in (('L', 1), ('R', -1)): D['th' + q] = hip + np.einsum('fab,b->fa', D['pel'], np.array([g * HIPW, 0, 0]))
    # the chest: his own turn and lean instead of the donor's (which turns only after the hit); arms ride on it, the cutlass hand is led afterwards
    che = Ro.from_euler('yxz', np.c_[f('tilt'), f('lean'), f('chest')], degrees=True).as_matrix(); d = che @ np.swapaxes(D['che'], 1, 2); piv = (D['clL'] + D['clR']) / 2; O = dict(D); O['che'] = che
    for k in M.UP[3:]: O[k] = np.einsum('fab,fb->fa', d, D[k]) if k in M.VEC else np.einsum('fab,fb->fa', d, D[k] - piv) + piv
    D = O; D['hea'] = Ro.from_euler('yxz', np.c_[f('tilt') * .3, f('headlean'), f('chest') * .16], degrees=True).as_matrix(); D['nec'] = D['hea']
    # feet: the left one steps, the right heel comes up when the weight has gone
    go, bk = ease(t, *c['step'][0]), ease(t, *c['step'][1]); L, IN, up, up2 = c['step'][2]; mv = np.c_[-IN * (go - bk), -L * (go - bk), up * np.sin(np.pi * go) ** 1.2 + up2 * np.sin(np.pi * bk) ** 1.2]; D['foL'] = S['foL'] + mv; pit = np.radians(14) * np.sin(np.pi * go) * np.cos(np.pi * go * .9) - np.radians(8) * np.sin(np.pi * bk); D['toL'] = D['foL'] + (S['toL'] - S['foL']) + np.c_[0 * t, 0 * t, .13 * np.sin(pit)]
    heel = f('heel'); R0 = T.solve(S)['R'][:, IX['RightFoot']]; Rf = F.foot('R', R0, heel, .7); D['fRR'], D['tRR'] = Rf, F.toes('R', Rf, heel); D['foR'] = S['foR'] + np.einsum('fab,b->fa', R0 - Rf, F.arm('R')); D['toR'] = D['foR'] + np.einsum('fab,b->fa', Rf, POS[IX['RightToeBase']] - POS[IX['RightFoot']])
    for q, g in (('L', 1), ('R', -1)): D['ca' + q] = (D['th' + q] + D['fo' + q]) / 2 + np.array([g * .06, -.12, 0]) + (S['ca' + q] - (S['th' + q] + S['fo' + q]) / 2) * [1, 0, 0]
    # cutlass hand: the donor's path seen from the hips, plus a few centimetres per key; blade turned per key
    z = D['che'] @ np.array([0, 0, 1.]); fw = D['che'] @ np.array([0, 1., 0]); D['uaR'] = D['clR'] + (Ro.from_rotvec(z * np.radians(f('clav'))[:, None]) * Ro.from_rotvec(fw * np.radians(f('clavup'))[:, None])).apply(D['uaR'] - D['clR'])      # shoulder pulled forward (+) or back, and up over the first rib
    q = T.solve(D); path = ha0 + np.stack([f('hx'), -f('hy'), f('hz')], 1); D['blR'] = Ro.from_euler('xyz', np.stack([f('bx'), f('by'), f('bz')], 1), degrees=True).apply(M.lerpdir(M.stand()['blR'], D0['blR'], w)); D['fdR'] = D['fdR']
    fd0 = D0['fdR']; D['fdR'] = T.nz(M.lerpdir(M.stand()['fdR'], fd0, w)); D = M.reach(D, q, 'R', path, f('elbow')); D = M.steady(D, 'R', c.get('swing', 3.), c.get('keep', 1.) * ease(t, .36, .46) * (1 - ease(t, .82, .94))); D = M.relax(D, 'R', roll=f('roll')); D = M.even(D, 'R', 1.8, 1 - ease(t, .30, .42)); q = T.solve(D); hl = q['p'][:, IX['LeftHand']] + np.einsum('fab,fb->fa', che, np.stack([f('lx'), -f('ly'), f('lz')], 1)); wl = (ease(t, .20, .28) * (1 - ease(t, .48, .60)))[:, None]; hl = hl * (1 - wl) + gaussian_filter1d(hl, c.get('softleft', 1.5), axis=0, mode='nearest') * wl; D = M.reach(D, q, 'L', hl); D = M.steady(D, 'L', 3.); w0 = M.wrist(T.solve(S), 'L')[0]; k = f('lefthand'); D = M.setwrist(D, 'L', w0[0] * (1 - k) - 14 * k, w0[1] * (1 - k), w0[2] % 360 * (1 - k) + 180 * k); return M.settle(T.solve(D), *c.get('settle', (6, 6)))
def table(q):
    R, p, tip = q['R'], q['p'], q['tip']; h = p[:, IX['RightHand']]; v = lambda x: np.r_[0, np.linalg.norm(np.diff(x, axis=0), axis=1)] * 30; sp, hs = v(tip), v(h) / 1.546; b = R[:, IX['Sword'], :, 1]; e = -R[:, IX['Sword'], :, 2]; g = lambda x: ' '.join(f'{i:5.2f}' for i in x * [1, -1, 1]); vv = np.gradient(tip, axis=0); W = M.wrist(q, 'R')
    print('  f    s | tip side fwd up   m/s | hand  H/s | blade | edge off | wrist flex, tilt, roll | elbow bend | hand-head | left foot side fwd up | pelvis')
    for i in range(len(p)): x = vv[i] - b[i] * (vv[i] @ b[i]); off = np.degrees(np.arccos(np.clip(e[i] @ x / (np.linalg.norm(x) + 1e-9), -1, 1))); print(f"{i:3d} {i / 30:4.2f}{'*' if i == HIT else ' '}| {g(tip[i])} {sp[i]:5.1f} | {g(h[i])} {hs[i]:4.1f} | {g(b[i])} | {off:4.0f} | {W[i][0]:4.0f} {W[i][1]:4.0f} {W[i][2]:4.0f} | {M.bend(q, 'R')[i]:4.0f} | {np.linalg.norm(h[i] - p[i, IX['Head']] - [0, -.03, .04]):4.2f} | {g(p[i, IX['LeftFoot']])} | {g(p[i, IX['Hips']])}")
if __name__ == '__main__':
    import audition as A
    q = attack(); A.numbers('attack', q, HIT / 30); table(q)
    x = T.solve(M.rep(M.stand(), 2)); J = json.loads((P / 'work/audition.json').read_text())['Attack']['0 installed']; o = T.take(*J[:5]); po = o['p'].copy(); po[..., :2] -= (po[0, IX['LeftFoot'], :2] + po[0, IX['RightFoot'], :2]) / 2
    A.write('Blow', {'attack': (q['R'], q['p']), 'installed': (o['R'], po), 'stand': (x['R'], x['p'])}); (P / 'work/film/hits_Blow.json').write_text(json.dumps({'attack': HIT, 'installed': 27, 'stand': 0}))
