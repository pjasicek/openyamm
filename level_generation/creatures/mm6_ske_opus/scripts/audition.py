"""audition.py <group> : every candidate of work/audition.json on the stick skeleton -> work/film/proxy_<group>.glb (one clip per candidate), with numbers for blows.
An entry: [donor key, clip, start s, end s, rate, hit s or null (then the frame in which the point crosses his middle line in front, right to left)]. Candidates are named by letters only."""
import json, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import glbw, proxy as X, cutlass, retarget as T
from proxy import IX, POS, PA, NAMES
def yaw(R): f = -R[..., :, 1]; return np.degrees(np.arctan2(f[..., 0], -f[..., 1])), np.degrees(np.arctan2(np.hypot(R[..., 0, 2], R[..., 1, 2]) * np.sign(-(R[..., 1, 2])), R[..., 2, 2]))
def turn(R): from scipy.spatial.transform import Rotation as Ro; q = Ro.from_matrix(R[1:] @ np.swapaxes(R[:-1], -1, -2)).magnitude() * 30; return np.degrees(np.r_[0, q])
def numbers(n, c, hit):
    R, p, tip = c['R'], c['p'], c['tip']; v = np.r_[np.zeros((1, 3)), np.diff(tip, axis=0)] * 30; sp = np.linalg.norm(v, axis=1); y = -tip[:, 1]; cr = [i for i in range(1, len(tip)) if tip[i - 1, 0] < 0 <= tip[i, 0] and y[i] > .4]; k = round(hit * 30) if hit is not None else max(cr, key=lambda i: sp[i]) if cr else int(np.argmax(sp * (y > .3))); hv = np.linalg.norm(np.diff(p[:, IX['RightHand']], axis=0), axis=1).max() * 30
    hy, hl = yaw(R[:, IX['Hips']]); cy, cl = yaw(R[:, IX['Spine2']]); pk = [int(np.argmax(turn(R[:, IX[q]])[max(0, k - 12):k + 7])) + max(0, k - 12) - k for q in ('Hips', 'Spine2', 'RightArm', 'RightForeArm', 'Sword')]; b = R[:, IX['Sword'], :, 1]; w = range(max(0, k - 14), k)
    back = max(w, key=lambda i: b[i, 1] + .5 * p[i, IX['RightHand'], 1]) if len(w) else 0; ed = -R[k, IX['Sword'], :, 2]; vv = v[k] - b[k] * (v[k] @ b[k]); eg = np.degrees(np.arccos(np.clip(ed @ vv / (np.linalg.norm(vv) + 1e-9), -1, 1))); hd = np.linalg.norm(p[:, IX['RightHand']] - (p[:, IX['Head']] + [0, -.03, .04]), axis=1).min()
    fL, fR = (np.ptp(p[:, IX[s + 'Foot'], :2], axis=0).max() for s in ('Left', 'Right')); pel = p[:, IX['Hips']]
    print(f'{n:12s}{(len(R) - 1) / 30:5.2f}s hit {k / 30:4.2f} tip {sp[k]:5.1f} m/s at x{tip[k, 0]:5.2f} fwd{y[k]:5.2f} z{tip[k, 2]:5.2f} | hand {hv / 1.546:4.1f} H/s | blade back-most {np.degrees(np.arcsin(np.clip(b[back, 1], -1, 1))):4.0f} deg behind at {back - k:3d} | edge off {eg:4.0f} | hips yaw {hy.min():4.0f}..{hy.max():4.0f} chest {cy.min():4.0f}..{cy.max():4.0f} lean {cl.min():4.0f}..{cl.max():4.0f} | pelvis fwd {-pel[:, 1].min() + pel[0, 1]:5.2f} down {pel[0, 2] - pel[:, 2].min():5.2f} | peaks h c a f b {pk} | feet {fL:4.2f} {fR:4.2f} | hand-head {hd:4.2f}'); return k
def gait(n, c):
    R, p = c['R'], c['p']; N = len(R) - 1; T_ = N / 30; pel = p[:, IX['Hips']]; sp, st = [], []
    for s in ('Left', 'Right'):
        a = p[:, IX[s + 'Foot']]; low = a[:, 2] < a[:, 2].min() + .010; v = np.diff(a - pel * [1, 1, 0], axis=0)[:, 1] * 30; k = low[1:] & low[:-1]; sp += list(v[k]); st.append(low.mean())
    v = np.median(sp); j = [IX[q] for q in NAMES if q != 'Sword']; gap = np.degrees(max(T.Ro_(R[0, i].T @ R[-1, i]) for i in j)); b = pel[:, 2]; cy = yaw(R[:, IX['Spine2']])[0]; hy = yaw(R[:, IX['Hips']])[0]; el = [np.degrees(np.arccos(np.clip((T.nz(p[:, IX[s + 'ForeArm']] - p[:, IX[s + 'Arm']]) * T.nz(p[:, IX[s + 'Hand']] - p[:, IX[s + 'ForeArm']])).sum(1), -1, 1))) for s in ('Left', 'Right')]
    print(f'{n:12s}{T_:5.2f}s stride {v * T_:5.2f} m speed {v:4.2f} m/s ({v / .836:4.2f} leg/s)  slip of the planted foot {np.std(sp):5.2f} m/s  on the ground {st[0]:.2f} {st[1]:.2f}  bob {np.ptp(b):.3f}  loop gap {gap:4.0f} deg  hips yaw {np.ptp(hy):3.0f} chest {np.ptp(cy):3.0f}  elbow L {el[0].min():.0f}-{el[0].max():.0f} R {el[1].min():.0f}-{el[1].max():.0f}')
def fall(n, c):
    p = c['p']; h = p[:, IX['Head'], 2]; b = p[:, IX['Hips'], 2]; T_ = (len(p) - 1) / 30; e = p[-1]; low = p[:, :, 2].min(1); d = np.hypot(*(e[IX['Hips'], :2] - p[0, IX['Hips'], :2])); g = np.diff(h) * 30; still = next((i for i in range(len(p)) if np.abs(p[i:] - e).max() < .03), len(p) - 1)
    print(f'{n:12s}{T_:5.2f}s settled {still / 30:4.2f}  hips below .3 m at {np.argmax(b < .3) / 30 if (b < .3).any() else -1:5.2f}  head below .25 m at {np.argmax(h < .25) / 30 if (h < .25).any() else -1:5.2f}  fastest head {g.min():5.1f} m/s  corpse {d:4.2f} m away, highest joint {e[:, 2].max():4.2f}  lowest joint in the clip {low.min():5.2f}')
def write(group, clips):
    G = glbw.Glb('OpenYAMM mm6_ske_opus proxy'); G.mat('bone', (.80, .77, .68)); G.mat('dark', (.03, .03, .03)); G.mat('eye', (.75, .03, .02), emit=(.6, 0, 0)); G.mat('blade', (.62, .36, .22), .5, .5); B = T.bind(); G.rig(['mixamorig:' * (n != 'Sword') + n for n in NAMES], PA, B, POS, clips)
    parts = X.mesh() + [((V @ T.SW0.T) + POS[IX['Sword']], F, 3, IX['Sword'], a) for V, F, m, j, a in cutlass.parts]; G.mesh('Skeleton', parts, skin=0); G.save(P / f'work/film/proxy_{group}.glb')
if __name__ == '__main__':
    g = sys.argv[1]; A = json.loads((P / 'work/audition.json').read_text())[g]; out, hits = {}, {}
    for n, (key, clip, t0, t1, rate, hit) in A.items():
        c = T.take(key, clip, t0, t1, rate); hits[n] = numbers(n, c, hit) if g == 'Attack' else (gait(n, c) if g in ('Walk', 'Run') else fall(n, c) if g == 'Death' else 0) or 0; q = c['p'].copy(); q[..., :2] -= q[:, :1, :2] if g in ('Walk', 'Run') else q[:1, :1, :2] if g != 'Attack' else (q[0, IX['LeftFoot'], :2] + q[0, IX['RightFoot'], :2]) / 2; out[n] = (c['R'], q)
    write(g, out); (P / f'work/film/hits_{g}.json').write_text(json.dumps(hits))
