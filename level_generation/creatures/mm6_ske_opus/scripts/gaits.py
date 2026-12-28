"""Walk, run and sprint on the stick skeleton. Trunk and arms of one donor, legs of the same or another one in step with it (work/gaits.json); the feet are set again so that the sole that carries stands still on
the ground: heel first, then the whole foot, then the ball. gait(name) -> (solved loop, stride). The last frame repeats the first."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import retarget as T, moves as M, footline as F
from moves import Ro, ease
from proxy import IX, POS, LEN, HIPW, ANK
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator as Pchip
C = json.loads((P / 'work/gaits.json').read_text()); PTS, VEC, ROT = M.PTS, M.VEC, M.ROT
HEEL, BALL = np.array([-.045, -ANK]), np.array([.128, -ANK])        # sole points in the foot's own plane: along the foot, up from the ankle
def close(D):
    n = len(D['pel']) - 1; w = (np.arange(n + 1) / n - .5)[:, None]; O = dict(D)
    for k in PTS + VEC: O[k] = D[k] + (D[k][:1] - D[k][-1:]) * w
    for k in VEC: O[k] = T.nz(O[k])
    for k in ROT: g = Ro.from_matrix(D[k][-1].T @ D[k][0]).as_rotvec(); O[k] = D[k] @ Ro.from_rotvec(g * w).as_matrix()
    return O
def roll(D, s): return {k: (np.concatenate([np.roll(v[:-1], s, 0), np.roll(v[:-1], s, 0)[:1]]) if isinstance(v, np.ndarray) and v.ndim > 1 else v) for k, v in D.items()}
def smooth(x, s): return x if not s else np.concatenate([(y := gaussian_filter1d(x[:-1], s, axis=0, mode='wrap')), y[:1]])
def soften(D, s):
    O = dict(D)
    for k in PTS + VEC: O[k] = smooth(D[k], s)
    for k in VEC: O[k] = T.nz(O[k])
    for k in ROT: O[k] = np.array([T.orth(r) for r in smooth(D[k], s)])
    return O
def toward(R, k):
    """swing about the mean attitude, scaled per axis (lean, tilt, turn)"""
    m = T.orth(R[:-1].mean(0)); v = Ro.from_matrix(R @ m.T).as_rotvec(); return Ro.from_rotvec(v * np.asarray(k, float)).as_matrix() @ m
def load(q, n):
    z, _ = T.load(q[0]); a, b = q[2:4] if len(q) > 2 else (0, (len(z[q[1] + '|R']) - 1) / 30); D = M.own(T.solve(T.donor(q[0], q[1], times=np.linspace(a, b, n + 1)))); c = (D['thL'] + D['thR']) / 2 * [1, 1, 0]
    for k in PTS: D[k] = D[k] - c.mean(0)
    return soften(close(D), q[4] if len(q) > 4 else 0)
def gait(name, c=None):
    c = c or C[name]; n = c['n']; D = load(c['upper'], n); G = load(c['legs'], n) if c['legs'] != c['upper'] else D; fw = lambda E, s: int(np.argmax(-E['fo' + s][:-1, 1])); 
    if G is not D: G = roll(G, fw(D, 'L') - fw(G, 'L') + c.get('phase', 0))
    v = c['stride'] / (n / 30); t = np.arange(n + 1) / 30; O = dict(D); hip = (G['thL'] + G['thR']) / 2; m = hip[:-1].mean(0); hip = np.array([0, 0, c['hip']]) + (hip - m) * [c['side'], c['along'], c['bob']]; O['pel'] = toward(G['pel'], c['pel']); lean = Ro.from_euler('x', c.get('pelvislean', 0), degrees=True).as_matrix(); O['pel'] = lean @ O['pel']
    for s, g in (('L', 1), ('R', -1)): O['th' + s] = hip + np.einsum('fab,b->fa', O['pel'], np.array([g * HIPW, 0, 0]))
    che = Ro.from_euler('x', c.get('lean', 0), degrees=True).as_matrix() @ toward(D['che'], c['che']); d = che @ np.swapaxes(D['che'], 1, 2); piv = (D['clL'] + D['clR']) / 2; O['che'] = che
    for k in M.UP[3:]: O[k] = np.einsum('fab,fb->fa', d, D[k]) if k in VEC else np.einsum('fab,fb->fa', d, D[k] - piv) + piv
    O['hea'] = Ro.from_euler('x', c.get('headlean', 0), degrees=True).as_matrix() @ toward(D['hea'], c['hea']); O['nec'] = O['hea']
    for s, g in (('L', 1), ('R', -1)):
        a = G['fo' + s]; e = G['to' + s] - a; pit = np.degrees(np.arctan2(e[:, 2], np.hypot(e[:, 0], e[:, 1])) - M.PIT0); y = -a[:, 1] * c['reach'] + c.get('shift', 0); z = a[:, 2].copy(); x = a[:, 0]; f0 = int(np.argmax(y[:-1])) + c.get('late', 0); ns = round(c['stance'] * n); st = (f0 + np.arange(ns + 1)) % n; u = np.arange(ns + 1) / ns
        # pitch while it carries: a little toe up at the strike, flat, then the heel rises
        # one curve over the whole step (PCHIP, 'roll' = when the heel begins to rise, 'peak' = steepest foot in the swing and when), so the heel leaves the ground without a jump
        kk = np.arange(0, n + 1) / 1.; ks = [0, .22 * ns, c['roll'] * ns, ns, ns + c['peak'][1] * (n - ns), ns + .93 * (n - ns), n, n + .22 * ns]; kv = [c['strike'], 0, 0, -c['push'], -c['peak'][0], c['strike'], c['strike'], 0]; pq = Pchip(ks, kv)(kk); pq = gaussian_filter1d(np.r_[pq[:-1]], c.get('round', .6), mode='wrap'); p = pq[:ns + 1]
        # attitude over the whole step: heel up in degrees, share of the oblique axis, bend of the toes (flat on the floor while they carry, let go over c['letgo'] frames after the last contact)
        ph = np.arange(n); go = 1 - ease(ph, ns, ns + c.get('letgo', 4.5)); over = np.where(ph <= ns, 1., go); kf = c.get('oblique', .7) * over * (pq < 0); be = np.maximum(-pq, 0) * np.where(ph <= ns, 1., 0) + np.maximum(-pq[ns], 0) * np.where(ph > ns, go, 0) + c.get('hang', 0) * np.where(ph > ns, 1 - go, 0) * np.sin(np.pi * np.clip((ph - ns) / (n - ns), 0, 1)); Yw = F.yaw(s, c.get('toeout', 8)); Rf = F.foot(s, Yw, -pq, kf); Rt = F.toes(s, Rf, be)
        J0 = F.arm(s); H0 = np.array([-F.SD[1] * -1, F.SD[0], 0]) * [g * -1, 1, 1] * -HEEL[0] + [0, 0, HEEL[1]]; piv = np.where((p < 0)[:, None], J0, H0); d3 = piv @ Yw.T - np.einsum('fab,fb->fa', Rf[:ns + 1], piv); base = (y[st] + v * u * ns / 30).mean(); ay = base - v * u * ns / 30 - d3[:, 1]; az = ANK + d3[:, 2]; ax = g * c['width'] + d3[:, 0]
        Y, Z, X, Q = y.copy(), z.copy(), x.copy(), pit.copy(); Q[st], Y[st], Z[st], X[st] = p, ay, az, ax; sw = (f0 + ns + np.arange(1, n - ns)) % n; k = np.arange(1, n - ns) / (n - ns)
        # swing: Hermite path from lift-off to strike with the donor's lift
        T_ = (n - ns) / 30; h00, h10, h01, h11 = 2 * k**3 - 3 * k**2 + 1, k**3 - 2 * k**2 + k, -2 * k**3 + 3 * k**2, k**3 - k**2; V1 = (ay[-1] - ay[-2]) * 30; Y[sw] = h00 * ay[-1] + h10 * T_ * V1 * c.get('follow', .8) + h01 * ay[0] + h11 * T_ * -v * c.get('retract', .8); X[sw] = h00 * ax[-1] + h01 * ax[0] + g * c.get('swingout', 0) * np.sin(np.pi * k); V2 = (az[-1] - az[-2]) * 30
        up = c['lift']; Z[sw] = h00 * az[-1] + h10 * T_ * V2 + h01 * az[0] + up * np.sin(np.pi * k ** c.get('early', .75)) ** c.get('liftpow', 1.15); Q[sw] = pq[ns + 1:]
        if s == 'L': at = (np.arange(n + 1) - f0) % n; HZ = Z + (Rf[at] @ H0)[:, 2]; BZ = Z + (Rf[at] @ J0)[:, 2]; O['heel'] = np.roll(HZ[:n], -f0) * 1000; O['heelraw'] = HZ[:n] * 1000; O['ball'] = np.roll(BZ[:n], -f0) * 1000
        ra = np.zeros(n); lv = c.get('raise', []); ra[:len(lv)] = lv; Z = Z + ra[(np.arange(n + 1) - f0) % n]; O['f0' + s] = f0; A = np.stack([X, -Y, Z], 1); A[-1] = A[0];        # 'raise': m per key from the first contact on, so that the toes stay out of the floor between the keys too (floor_fit.py)
        Q[-1] = Q[0]; q = np.radians(Q) + M.PIT0; at = (np.arange(n + 1) - f0) % n; O['fR' + s], O['tR' + s] = Rf[at], Rt[at]; to = np.radians(c.get('toeout', 8)) * g; O['fo' + s] = A; L = np.linalg.norm(POS[IX['LeftToeBase']] - POS[IX['LeftFoot']]); O['to' + s] = A + L * np.stack([np.cos(q) * np.sin(to), -np.cos(q) * np.cos(to), np.sin(q)], 1); mid = (O['th' + s] + A) / 2; O['ca' + s] = mid + np.array([g * c.get('kneeout', .02), -.3, .05])
    # arms: re-timed with the chest; cutlass hand carried where the settings want it, blade kept inside the wrist
    q = T.solve(O)
    for s, S in (('R', 'Right'), ('L', 'Left')):
        w = c['arm' + s]; own = q['p'][:, IX[S + 'Hand']]; m = own[:-1].mean(0); hand = m + (own - m) * w['swing'] + np.array(w['off']) * [1, -1, 1]; O = M.reach(O, q, s, hand, w.get('swivel', 0.)) if 'pole' not in w else M.arm(O, q, s, hand, np.einsum('fab,b->fa', che, T.nz(np.array(w['pole'], float) * [1, -1, 1]))); q2 = T.solve(O)
        if s == 'L': O = M.setwrist(O, 'L', -12, 0, 180 + w.get('turn', 0))
        else: y = -hand[:, 1]; k = ease(smooth(np.roll(np.r_[y[:-1]], w.get('lag', 1))[np.r_[0:n, 0]], 1.), y.min(), y.max()); O = M.alongarm(O, 'R', M.lerpdir(T.nz(np.array(w['back'], float) * [1, -1, 1]), np.repeat(T.nz(np.array(w['fore'], float) * [1, -1, 1])[None], n + 1, 0), k)); O = M.loopeven(O, 'R', w['even']) if 'even' in w else O      # blade level while the hand is behind, upright in front, a frame late
    q = T.solve(O); short = [np.linalg.norm(q['p'][:, IX[S + 'Foot']] - O['fo' + S[0]], axis=1).max() for S in ('Left', 'Right')]; q['short'] = max(short); q['f0'] = dict(Left=O['f0L'], Right=O['f0R']); q['heel'], q['ball'], q['heelraw'] = O['heel'], O['ball'], O['heelraw']; return q, c['stride']
if __name__ == '__main__':
    import audition as A, checks as Q
    out = {}
    for k in (sys.argv[1:] or list(C)):
        q, s = gait(k); print(f"== {k}: {C[k]['n'] / 30:.2f} s, stride {s} m, {s / C[k]['n'] * 30:.2f} m/s, foot out of reach {q['short'] * 1000:.0f} mm"); Q.check(k, q); out[k] = (q['R'], q['p'])
    A.write('Gait', out); (P / 'work/film/hits_Gait.json').write_text(json.dumps({k: 0 for k in out}))
