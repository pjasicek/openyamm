"""His death on the stick skeleton, after the six native frames: the knees give way over planted feet, the left knee falls outwards, the pelvis hits the ground, he slumps, tips to his right,
the skull lands last, the cutlass falls flat out of the opening fist. death() -> solved clip. python3 death.py prints contacts."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M
from moves import Ro, ease, curve, rots, path
from proxy import IX, POS, LEN, HIPW, ANK
N = 49; SIT = .60
# time, then: to his left, forward, up (metres) or forward lean, roll to his right, turn to his left (degrees)
HIP = [[0, 0, 0, .838], [.10, .005, .015, .826], [.22, .035, -.03, .73], [.34, .05, -.13, .55], [.46, .05, -.27, .30], [.58, .035, -.41, .072], [.66, .03, -.43, .086], [.76, .01, -.44, .085], [.88, -.01, -.44, .101], [1.0, -.03, -.44, .107], [1.9, -.03, -.44, .107]]
PEL = [[0, 0, 0, 0], [.10, -4, 0, 0], [.34, 6, -5, 0], [.50, -4, 0, 0], [.62, -13, 11, 0], [.74, -17, 26, 0], [.90, -20, 46, 2], [1.0, -21, 54, 4], [1.9, -21, 54, 4]]
CHE = [[0, -2, 0, 0], [.09, -13, -3, -6], [.22, -2, -10, -8], [.34, 6, -12, -8], [.44, 9, -2, -5], [.54, 8, 12, -2], [.66, 12, 30, 0], [.78, 6, 54, 0], [.90, -6, 80, 2], [.99, -15, 101, 4], [1.06, -16, 96, 4], [1.14, -16, 98.5, 4], [1.9, -16, 98.5, 4]]
HEA = [[0, 1, 0, 0], [.09, -20, -4, -4], [.22, -6, -16, 0], [.34, 2, -18, 2], [.46, 6, -8, 2], [.56, 0, 4, 2], [.68, 18, 18, 4], [.80, 8, 38, 4], [.92, -4, 70, 4], [1.02, -16, 100, 8], [1.09, -22, 111, 10], [1.16, -20, 109, 14], [1.24, -22, 117, 16], [1.9, -22, 117, 16]]
JAW = [[0, 0], [.09, 14], [.22, 6], [.46, 10], [.60, 22], [.78, 14], [1.09, 6], [1.15, 14], [1.26, 9], [1.9, 9]]
HR = [[.12, -.47, -.12, .87], [.24, -.48, -.10, .73], [.36, -.50, -.13, .54], [.48, -.54, -.20, .33], [.60, -.60, -.24, .17], [.70, -.67, -.22, .116], [.80, -.74, -.18, .098], [.92, -.81, -.15, .073], [1.08, -.86, -.12, .070], [1.9, -.86, -.12, .070]]
HL = [[.12, .42, .14, .98], [.24, .56, .06, .80], [.36, .58, -.04, .62], [.50, .54, -.18, .42], [.62, .46, -.32, .27], [.74, .38, -.42, .27], [.86, .28, -.50, .33], [1.0, .15, -.56, .26], [1.12, .05, -.575, .180], [1.24, -.012, -.535, .098], [1.33, -.022, -.525, .086], [1.9, -.022, -.525, .086]]
PR = [[0, .79, .26, -.56], [.55, -.5, -.7, -.1], [.8, -.3, -.3, .85], [1.9, 0, -.3, .85]]; PL = [[0, .8, -.5, .2], [.6, .5, -.8, .1], [1.0, .5, -.3, .8], [1.25, .37, -.67, .645], [1.9, .37, -.67, .645]]
WL = [[0, -12, 0, 180], [.98, -12, 0, 180], [1.30, 21, 3, 238], [1.9, 21, 3, 238]]        # free wrist (bend, tilt, turn): goes limp, the fingertips come to rest on the floor behind the back
BL = [[.12, -.40, .88, .16], [.24, -.70, .55, .32], [.38, -.62, .45, .52], [.50, -.50, .60, .45], [.62, -.45, .80, .30], [.74, -.42, .90, .12], [.82, -.40, .92, .025], [.90, -.38, .92, .03], [.98, -.36, .93, -.01], [1.9, -.36, .93, -.01]]
KL = [[0, .1, .9, 0], [.10, .3, .9, 0], [.28, 1.1, .7, .2], [.46, 1.2, .5, .6], [.60, .5, .4, 1], [.74, .05, .3, 1], [1.0, -.25, .3, 1], [1.25, -.55, .25, .9], [1.9, -.58, .25, .9]]; KR = [[0, -.1, .9, 0], [.28, -.35, 1, .1], [.42, -.6, .8, .6], [.56, -.7, .5, .8], [.72, -.9, .3, .55], [.86, -.95, .3, .2], [1.0, -.95, .3, .06], [1.9, -.95, .3, .05]]
FR = [[0, 0, 0, 0], [.30, 0, 0, 0], [.46, -.05, .10, .002], [.60, -.12, .24, 0], [.76, -.16, .31, 0], [.94, -.17, .33, 0], [1.9, -.17, .33, 0]]        # the right foot skids forward and out as he drops: that knee stays in front of the ribs
ROLL = [[0, 0], [.52, 0], [.80, 42], [.94, 74], [1.02, 82], [1.9, 82]]        # the right foot tips onto its outer edge as the leg falls flat
ROLLL = [[0, 0], [.30, 0], [.46, 11], [.58, 11], [.78, 0], [1.9, 0]]        # the left foot gives a little outwards while that knee falls out, so the outer ankle stays off the heel bone
def KEEP(t): return 0 * t        # the right elbow starts on the stand's own side and goes round the outside, clear of floor and skull: all of its swing is evened out
def keyed(K, N, w, knees=True):
    """a clip from keys over planted feet: HIP, PEL, CHE, HEA, JAW, hand paths HR and HL with elbow sides PR and PL, blade BL, knee sides KL and KR; w = how far the hands have left the stand (0..1 per frame)"""
    t = np.arange(N) / 30; S = M.rep(M.stand(), N); q0 = T.solve(S); D = dict(S); hip = path(K['HIP'], t); D['pel'], D['che'], D['hea'] = rots(K['PEL'], t), rots(K['CHE'], t), rots(K['HEA'], t, .015); D['nec'] = D['hea']; D['jaw'] = curve(K['JAW'], t)
    for c, g in (('L', 1), ('R', -1)): D['th' + c] = hip + np.einsum('fab,b->fa', D['pel'], np.array([g * HIPW, 0, 0]))
    d = D['che'] @ np.swapaxes(S['che'], 1, 2); piv = (S['clL'] + S['clR']) / 2
    for k in M.UP[3:]: D[k] = np.einsum('fab,fb->fa', d, S[k]) if k in M.VEC else np.einsum('fab,fb->fa', d, S[k] - piv) + piv
    for c in 'LR':        # a foot that loses its hold skids: F keys, metres from where it stood
        if 'F' + c in K: d = path(K['F' + c], t); D['fo' + c], D['to' + c] = S['fo' + c] + d, S['to' + c] + d
    for c in 'LR': D['ca' + c] = (D['th' + c] + D['fo' + c]) / 2 + (T.nz(path(K['K' + c], t)) * .3 if knees else (S['ca' + c] - (S['th' + c] + S['fo' + c]) / 2))
    for c, m in (('R', 1), ('L', -1)):        # a foot tips onto its outer edge
        if ('ROLL' if c == 'R' else 'ROLLL') in K: a = curve(K['ROLL' if c == 'R' else 'ROLLL'], t); r = np.radians(a); d = np.c_[m * (.030 * np.cos(r) - .062 * np.sin(r) - .030), 0 * t, .041 * np.sin(r) + .062 * np.cos(r) - .062]; D['roll' + c] = m * a; D['fo' + c] = D['fo' + c] + d; D['to' + c] = D['to' + c] + d
    q = T.solve(D); w = np.asarray(w, float)[:, None]
    for c, S_ in (('R', 'Right'), ('L', 'Left')): own = q['p'][:, IX[S_ + 'Hand']]; e0 = q['p'][:, IX[S_ + 'ForeArm']] - (q['p'][:, IX[S_ + 'Arm']] + own) / 2; D = M.arm(D, q, c, own * (1 - w) + path(K['H' + c], t) * w, T.nz(e0) * (1 - w) + T.nz(path(K['P' + c], t)) * w)
    D = M.steady(M.steady(D, 'R', 4., K['KEEP'](t) if 'KEEP' in K else None), 'L', 4.); bl = M.lerpdir(S['blR'][0], T.nz(path(K['BL'], t)), w[:, 0]); D = M.alongarm(D, 'R', bl); w0 = M.wrist(q0, 'L')[0]; k = w[:, 0]; wl = [curve(np.array(K['WL'])[:, [0, i]], t) for i in (1, 2, 3)] if 'WL' in K else (-12, 0, 180); D = M.setwrist(D, 'L', w0[0] * (1 - k) + wl[0] * k, w0[1] * (1 - k) + wl[1] * k, w0[2] % 360 * (1 - k) + wl[2] * k); return T.solve(D)
def death(): return M.settle(keyed(globals(), N, ease(np.arange(N) / 30, .02, .26)), 6, 0)
if __name__ == '__main__':
    import audition as A, checks as Q
    q = death(); A.fall('death', q); Q.check('death', q); G = dict(pelvis=['Hips'], ribs=['Spine2'], skull=['Head', 'Jaw'], armR=['RightArm', 'RightForeArm'], handR=['RightHand'], armL=['LeftArm', 'LeftForeArm'], handL=['LeftHand'], legL=['LeftUpLeg', 'LeftLeg'], legR=['RightUpLeg', 'RightLeg'], feet=['LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'], blade=['Sword'])
    print('lowest point in mm\n   s  ' + ''.join(f'{k:>8s}' for k in G) + ' | hip up, m/s | feet moved mm'); f0 = Q.pts(q, 0, G['feet'])
    for i in range(0, N, 2): print(f'{i / 30:5.2f} ' + ''.join(f"{Q.pts(q, i, g)[:, 2].min() * 1000:8.0f}" for g in G.values()) + f" | {q['p'][i, IX['Hips'], 2]:.2f} {(q['p'][i, IX['Hips'], 2] - q['p'][max(i - 1, 0), IX['Hips'], 2]) * 30:5.1f} | {np.linalg.norm(Q.pts(q, i, G['feet']) - f0, axis=1).max() * 1000:.0f}")
    J = json.loads((P / 'work/audition.json').read_text())['Death']['0 installed']; o = T.take(*J[:5]); po = o['p'].copy(); po[..., :2] -= (po[0, IX['LeftFoot'], :2] + po[0, IX['RightFoot'], :2]) / 2
    A.write('Fall', {'death': (q['R'], q['p']), 'installed': (o['R'], po)}); (P / 'work/film/hits_Fall.json').write_text(json.dumps({'death': 0, 'installed': 0}))
