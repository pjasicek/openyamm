"""Solves the bow fist (his right hand, solved in the mirror) round the bow in one go: place and tilt of the grip in the hand, three hinges and the spread of every finger, the thumb over the first two fingers.
Phalanges are capsules with the radii of the mesh; every one of them wants to touch and none may go in. Writes scripts/grip.json (read by rig_mesh.py for the bow's place and by
clips.py for the fingers). Only needed again when the hand's mesh, the skeleton or the bow changes; run it on a rig.npz of the new hand, then rig_mesh.py."""
import json, sys
from motion import *
from scipy.optimize import least_squares
A_ = dict(x.split('=') for x in sys.argv[1:]); RG = float(A_.get('rg', 11.8)) * 1e-3; ARZ = .0034        # grip (an octagon, 11 mm over the corners), half an arrow
wr, F, A, N = g['handL']; HL = ix['B_L_Hand']; hv = W[:, HL] > .5; armv = isp('Hand.L'); hv &= armv; HV = V[hv]; HV = np.concatenate([V[FC[(hv[FC]).all(1)]].mean(1), HV])
K = [[ix[f'B_L_Finger{f}{i}'] for i in ('', 1, 2)] for f in range(5)]; L = np.array([[np.linalg.norm(loc[K[f][1]]), np.linalg.norm(loc[K[f][2]]), np.linalg.norm(g['tipsL'][f] - Bp[K[f][2]])] for f in range(5)]); TIP = np.array([BR[K[f][2]].T @ (g['tipsL'][f] - Bp[K[f][2]]) for f in range(5)])
T = V[FC[armv[FC].all(1)]]
def ray(o, d):
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(abs(a) < 1e-14, 1e-14, a); s = o - T[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = (q @ d) / a; t = (e2 * q).sum(1) / a; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-5); return t[ok].min() if ok.any() else np.nan
def rad(f, i):                                             # pad and side radius of a phalanx
    o = Bp[K[f][i]]; R = BR[K[f][i]]; e = Bp[K[f][i + 1]] if i < 2 else g['tipsL'][f]; c = [o + (e - o) * u for u in (.35, .5, .65)]; return np.nanmedian([ray(q, R[:, 2]) for q in c]), np.nanmedian([ray(q, R[:, 1] * k) for q in c for k in (1, -1)])
RD = np.array([[rad(f, i) for i in range(3)] for f in range(5)]); RD = np.where(np.isnan(RD), np.nanmedian(RD), RD); RD = np.clip(RD, .0045, .010); print('pad and side radii mm\n', (RD.transpose(2, 0, 1) * 1e3).round(1).tolist())
def chain(f, base, hinge):
    """Joints and tip of one finger with the hand in its rest pose."""
    R = BR[HL]; p = Bp[HL]; o = []; q = rv(np.asarray(base))
    for i in range(3): k = K[f][i]; p = p + R @ loc[k]; R = R @ BR[par[k]].T @ (q if i == 0 else np.eye(3)) @ BR[k] @ rv(np.array([0, hinge[i], 0])); o.append(p)
    return np.array(o + [p + R @ TIP[f]])
def seg(a, b, m=7): return a + (b - a) * np.linspace(0, 1, m)[:, None]
def unpack(x):
    c = wr + F * x[0] * .01 + N * x[1] * .01; ax = unit(A + F * x[2] + N * x[3]); fi = [(N * x[4 + 4 * j], x[5 + 4 * j:8 + 4 * j]) for j in range(4)]; return c, ax, [(x[20:23], np.array([0, x[23], x[24]]))] + fi
def away(p, c, ax): r = p - c; r = r - np.outer(r @ ax, ax); return np.linalg.norm(r, axis=1)
def both(v, k_in=4.0, k_out=1.0): return (k_in if v < 0 else k_out) * v * 1e3
def res(x, full=False):
    c, ax, H = unpack(x); C = [chain(f, *H[f]) for f in range(5)]; S = [[seg(C[f][i], C[f][i + 1]) for i in range(3)] for f in range(5)]; o = []; gap = np.zeros((5, 3)); side = []
    for f in range(1, 5):
        for i in range(3): v = away(S[f][i][1:] if i == 0 else S[f][i], c, ax).min() - RG - RD[f, i, 0]; gap[f, i] = v; o.append(both(v, 4, (.35, 1, 1.2)[i]))
        h = H[f][1]; tot = h + [0, 0, 0]; o += [2.5 * (h[2] - .62 * h[1]), 8 * max(0, -h[0]), 8 * max(0, h[0] - 1.45), 8 * max(0, h[1] - 1.75), 8 * max(0, h[2] - 1.25), 6 * max(0, -h[1]), 6 * max(0, -h[2]), 1.5 * H[f][0] @ N, 14 * max(0, abs(H[f][0] @ N) - .24)]
    n_ = unit(N - ax * (N @ ax))
    for f in range(1, 5): o += [3e3 * min(0, (C[f][2] - c) @ n_ - RG * .8), 1.5e3 * min(0, (C[f][1] - c) @ n_ + .004)]      # the grip lies inside the fist: the middle joints are beyond it, seen from the palm
    for f in range(5): d_ = np.linalg.norm(HV - C[f][3], axis=1).min() - RD[f, 2, 0] * .9; o.append(3e3 * min(0, d_))      # and no tip goes into the palm
    for f in range(1, 4):
        o += (np.array([4., 4., 3.]) * (H[f][1] - H[f + 1][1])).tolist()          # neighbours bend alike
        for i in (1, 2): v = np.linalg.norm(S[f][i][:, None] - np.concatenate(S[f + 1])[None], axis=2).min(1)[2:5].mean() - RD[f, i, 1] - RD[f + 1, i, 1]; side.append(v); o.append(both(v, 1.6, .9))
    z = (HV - c) @ ax; r = HV - c - np.outer(z, ax); nn = unit(N - ax * (N @ ax)); ff = np.cross(nn, ax); u = r @ ff; k = abs(u) < RG * .98; d = np.where(k, -(r @ nn) - np.sqrt(np.maximum(RG ** 2 - u ** 2, 0)), .03)      # signed: how far the palm lies under the grip
    pn = [np.sort(d[m])[:2].mean() if m.any() else .03 for m in ((z > .006) & (z < .04), (z < -.004) & (z > -.04))]; o += [both(v + .0008, 4, 1.2) for v in pn]
    t = [away(S[0][i], c, ax) - RG - RD[0, i, 0] for i in (1, 2)]; o += [both(min(0, t[0].min()), 4), both(min(0, t[1].min()), 4), .15 * t[0].min() * 1e3]; tg = []
    for f in (1, 2): v = np.linalg.norm(np.concatenate(S[0][1:])[:, None] - np.concatenate(S[f][1:])[None], axis=2).min() - RD[0, 2, 0] - RD[f, 2, 0]; tg.append(v); o.append(both(v, 3, 1.0))
    v = np.linalg.norm(np.concatenate(S[0][1:])[:, None] - S[1][0][None], axis=2).min() - RD[0, 2, 0] - RD[1, 0, 1]; o.append(3 * min(0, v) * 1e3)
    for i in (1, 2): u = unit(C[0][i + 1] - C[0][i]); o.append((3., 5.)[i - 1] * (u @ ax - (.05, -.30)[i - 1]))      # it runs across the grip, a little down over the fingers
    for i in (1, 2): m_ = C[0][i] * .5 + C[0][i + 1] * .5 - c; m_ = unit(m_ - ax * (m_ @ ax)); o.append((3., 7.)[i - 1] * (unit(C[0][i + 1] - C[0][i]) @ m_ + (0, .15)[i - 1]))      # and lies along the fist, it does not stand off
    mid = away(C[0][3][None], c, ax)[0]; o.append(.4 * min(0, mid - RG - .012) * 1e3); h = H[0][1]; o += [1.0 * np.linalg.norm(H[0][0]), 6 * max(0, h[1] - 1.0), 6 * max(0, h[2] - 1.5), 6 * max(0, -.15 - h[1]), 6 * max(0, -.1 - h[2])]
    for f in range(1, 5): o += (2.0 * (H[f][1] - [.95, .75, .55])).tolist()
    for f, j, w in ((1, 2, .35), (2, 3, .50)):                # the thumb closes over the first two fingers: its joint outside the first finger's end joint, its tip outside the second's
        k = C[f][2] * .6 + C[f][3] * .4; r = k - c; r = unit(r - ax * (r @ ax)); o += (.6 * w * (C[0][j] - (k + r * (RD[f, 2, 1] + RD[0, 2, 0]))) * 1e3).tolist()
    o += [2.0 * (x[2] - .2), 8.0 * x[3], 2.0 * (x[0] - 6.8)]
    return (np.array(o), c, ax, H, C, gap, side, pn, t, tg) if full else np.array(o)
if 'thumb' in A_:                                            # second stage, on a finished fist: only the thumb, over the ends of the first two fingers and round them (thumb=<json>)
    D_ = json.loads((P / A_['thumb']).read_text()); lift = lambda q: F * q[0] + A * q[1] + N * q[2]; c = wr + lift(D_['origin']); ax = unit(lift(D_['axes'][2])); h0 = np.radians(D_['hinge']); b0 = np.array(D_['base']); n_ = unit(N - ax * (N @ ax)); f_ = unit(F - ax * (F @ ax)); C = [None] + [chain(f, b0[f], h0[f]) for f in range(1, 5)]; S = [None] + [np.concatenate([seg(C[f][i], C[f][i + 1]) for i in range(3)]) for f in range(1, 5)]; R3 = [None] + [np.repeat(RD[f, :, 0] * .55 + RD[f, :, 1] * .45, 7) for f in range(1, 5)]
    WANT = [unit(f_ * .80 + n_ * .55 - ax * .25), unit(f_ * .93 - n_ * .10 - ax * .35)]; K_ = [C[f][2] * .5 + C[f][3] * .5 for f in (1, 2)]
    def th(x, full=False):
        q = chain(0, x[:3], np.array([0, x[3], x[4]])); t = [seg(q[1], q[2], 9)[2:], seg(q[2], q[3], 9)]; o = []; cl = []
        for i in (0, 1):
            g_ = away(t[i], c, ax).min() - RG - RD[0, i + 1, 0]; o.append(4e3 * min(0, g_)); m = [(np.linalg.norm(t[i][:, None] - S[f][None], axis=2) - R3[f][None]).min() - RD[0, i + 1, 0] for f in range(1, 5)]; cl.append((g_, *m)); o += [3.5e3 * min(0, v) for v in m]
            o += (6 * (unit(q[i + 2] - q[i + 1]) - WANT[i])).tolist()
        o += [.5e3 * max(0, cl[0][1]), 1.2e3 * max(0, min(cl[1][1], cl[1][2])), .7e3 * max(0, cl[1][2])]; k = K_[1] - c; k = unit(k - ax * (k @ ax)); o += (.12e3 * (q[3] - (K_[0] * .4 + K_[1] * .6 + n_ * .014 + f_ * .012))).tolist()
        o += [.6 * np.linalg.norm(x[:3]), 6 * max(0, x[3] - 1.1), 6 * max(0, x[4] - 1.4), 6 * max(0, -.1 - x[3]), 6 * max(0, -.1 - x[4])]; return (np.array(o), q, np.array(cl)) if full else np.array(o)
    rng = np.random.default_rng(1); R_ = sorted((least_squares(th, np.r_[rng.normal(0, .7, 3), rng.uniform(0, .9), rng.uniform(0, 1.2)], max_nfev=60, diff_step=1e-4) for _ in range(int(A_.get('n', 60)))), key=lambda r: r.cost); print('thumb costs', [round(r.cost, 1) for r in R_[:6]]); x = R_[0].x; o, q, cl = th(x, True); np.set_printoptions(suppress=True, precision=1)
    print('base', np.degrees(x[:3]), 'hinges', np.degrees(x[3:]), '\nclearance mm of middle and end: grip, four fingers\n', cl * 1e3, '\ndirection reached', [(unit(q[i + 2] - q[i + 1]) @ WANT[i]).round(2) for i in (0, 1)])
    D_['base'][0] = x[:3].tolist(); D_['hinge'][0] = [0., *np.degrees(x[3:]).tolist()]; json.dump(D_, open(P / A_.get('out', 'scripts/grip.json'), 'w'), indent=1); sys.exit()
rng = np.random.default_rng(int(A_.get('seed', 4))); best = None
for k in range(int(A_.get('n', 24))):
    x0 = np.r_[6.8 + rng.normal(0, .4), 2.9 + rng.normal(0, .2), rng.normal(.2, .1), rng.normal(0, .06), np.concatenate([[rng.normal(0, .08), rng.uniform(.5, 1.1), rng.uniform(.4, 1.0), rng.uniform(.3, .8)] for _ in range(4)]), rng.normal(0, .6, 3), rng.uniform(0, .6), rng.uniform(0, .9)]; r = least_squares(res, x0, loss='soft_l1', max_nfev=120, diff_step=1e-4)
    if best is None or r.cost < best.cost: best = r; print('start', k, 'cost', round(r.cost, 2), flush=True)
o, c, ax, H, C, gap, side, pn, t, tg = res(best.x, True); np.set_printoptions(suppress=True, precision=1)
print('axis in hand F N mm', (best.x[:2] * 10).round(1), 'tilt', best.x[2:4].round(2)); print('gap of each phalanx to the grip mm\n', gap[1:] * 1e3); print('beside each other mm', np.array(side) * 1e3); print('palm upper lower', np.array(pn) * 1e3, 'thumb to grip', [round(q.min() * 1e3, 1) for q in t], 'thumb to first and second finger', np.array(tg) * 1e3)
print('hinges deg\n', np.degrees([h[1] for h in H]).round(0), '\nspread', [round(math.degrees(h[0] @ N)) for h in H[1:]], 'thumb base', np.degrees(H[0][0]).round(0))
# along the grip: the arrow lies on the first finger's knuckle, on the outer side of the bow
by = unit(-F - ax * (-F @ ax)); by = unit(by * math.cos(.16) + unit(N - ax * (N @ ax)) * math.sin(.16)); bx = np.cross(by, ax); M = np.stack([bx, by, ax], -1)
R = BR[None].copy(); fingers(R, 'L', np.degrees([h[1] for h in H])[None], base=np.array([h[0] for h in H])); s = skin(R, fk(R, Bp[0][None]))[0]; q = (s - c) @ M; HR_ = armv & (W[:, [HL] + [k for f in range(1, 5) for k in K[f]]].sum(1) > .5)
E = FC[armv[FC].all(1)]; P3 = np.concatenate([q[E[:, i]] * (1 - u) + q[E[:, (i + 1) % 3]] * u for i in range(3) for u in np.linspace(0, 1, 9)[:-1]]); on = (abs(P3[:, 0] - .0180) < .004) & (abs(P3[:, 1]) < .05); top = P3[on, 2].max(); z0 = NZ - ARZ - top; print('highest point under the arrow, from the axis point', round(top * 1e3, 1), '-> the bow\'s origin', round(-z0 * 1e3, 1), 'mm along the grip; fist from', round((P3[abs(P3[:, 0]) < .03, 2].min() + z0) * 1e3), 'to', round((P3[(abs(P3[:, 1]) < .04), 2].max() + z0) * 1e3))
o0 = c - ax * z0; rel = lambda p: [float((p - wr) @ e) for e in (F, A, N)]
json.dump(dict(origin=rel(o0), axes=[[float(M[:, i] @ e) for e in (F, A, N)] for i in range(3)], base=[np.asarray(h[0]).tolist() for h in H], hinge=np.degrees([h[1] for h in H]).tolist()), open(P / A_.get('out', 'scripts/grip.json'), 'w'), indent=1)
