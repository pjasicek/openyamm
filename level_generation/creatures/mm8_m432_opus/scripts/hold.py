"""Both hands on one sword. The sword's path is given (place of the right fist, direction of the blade); the free choices are the roll of the sword about its own length, the swivel of each elbow, and how far the left fist is
turned round the round grip. For every frame all combinations are priced (wrist sideways and flexed, twist of forearm and upper arm, arm inside the trunk, elbow away from where it should be, edge not leading in the cut) and the
cheapest smooth way through the clip is taken (dynamic programming), so elbows never flip and arm lengths stay what they are."""
import json
from motion import *
from dress import fr, smooth_t
GP = json.loads((P / 'scripts/grip.json').read_text()); HINGE = np.array(GP['hinge']); THUMB['R'] = np.array(GP['base']); THUMB['L'] = THUMB['R'] * [1, -1, -1]      # the left fist is the mirror image of the right one
HR, HL, SWD, S1 = (ix[x] for x in ('B_R_Hand', 'B_L_Hand', 'Sword', 'B_Spine1')); K_R, O_R = BR[HR].T @ BR[SWD], loc[SWD]; _w, _F, _A, _N = g['handL']; _fan = np.c_[_F, _A, _N]; _y = unit(_fan @ np.array(GP['axes'][1])); _x = _fan @ np.array(GP['axes'][0]); _x = unit(_x - _y * (_x @ _y))
K_L, O_L = BR[HL].T @ np.c_[_x, _y, np.cross(_x, _y)], BR[HL].T @ _fan @ np.array(GP['origin']); LEFT = -.132; ein = lambda R, v: np.einsum('...ij,...j->...i', R, v)
RY = lambda a: np.stack([np.stack([np.cos(a), 0 * a, np.sin(a)], -1), np.stack([0 * a, 0 * a + 1, 0 * a], -1), np.stack([-np.sin(a), 0 * a, np.cos(a)], -1)], -2)
def tw(M): return 2 * np.arctan2(M[..., 2, 1] - M[..., 1, 2], 1 + M[..., 0, 0] + M[..., 1, 1] + M[..., 2, 2])
over = lambda x, a, s: np.maximum(0, np.abs(x) - a) ** 2 / s ** 2
C0 = np.array([0, -.033, 0]); DIM = np.array([.158, .124])
def frames(b, x0):
    """Sword frames along the blade directions b (n,3), carried without roll from the first one (x0 = across the blade there)."""
    x = [unit(x0 - b[0] * (x0 @ b[0]))]
    for f in range(1, len(b)): q = minrot(b[f - 1], b[f]) @ x[-1]; x.append(unit(q - b[f] * (q @ b[f])))
    x = np.array(x); return np.stack([x, b, np.cross(x, b)], -1)
def price(s, R, p, RH, T, th, pole, want):
    """RH (n,a,3,3) hand, T (n,a,3) its joint, th (t) swivel from the pole (n,3). -> cost (n,a,t), parts for the report."""
    a_, b_, c_ = (ix[f'B_{s}_{x}'] for x in ('UpperArm', 'Forearm', 'Hand')); l1, l2 = np.linalg.norm(loc[b_]), np.linalg.norm(loc[c_]); O = p[:, a_][:, None]; w = T - O; d = np.linalg.norm(w, axis=-1); far = np.maximum(0, d - (l1 + l2) * .995); D = np.minimum(d, (l1 + l2) * .995); w = w / d[..., None]
    e = pole[:, None] - (pole[:, None] * w).sum(-1)[..., None] * w; e = unit(e); q = np.cross(w, e); th = np.broadcast_to(th, (*d.shape, np.shape(th)[-1])); E = e[..., None, :] * np.cos(th)[..., None] + q[..., None, :] * np.sin(th)[..., None]; w = w[..., None, :]
    ca = np.clip((l1 ** 2 + D ** 2 - l2 ** 2) / (2 * l1 * D), -1, 1)[..., None, None]; sa = np.sqrt(1 - ca ** 2); u = w * ca + E * sa; K = O[..., None, :] + u * l1; H = O[..., None, :] + w * D[..., None, None]; f = unit(H - K); h = unit(np.cross(w, E))
    def frame(x): y = h - (h * x).sum(-1)[..., None] * x; y = unit(y); return np.stack([x, y, np.cross(x, y)], -1)
    Ru, Rf = frame(-u), frame(-f); y = np.einsum('naji,natj->nati', RH, Rf[..., 0]); side, flex = np.arctan2(-y[..., 1], y[..., 0]), np.arctan2(-y[..., 2], y[..., 0]); qc = np.swapaxes(R[:, ix[f'B_{s}_Clavicle']] @ BR[ix[f'B_{s}_Clavicle']].T, 1, 2)
    t2 = tw(np.einsum('natji,najk,kl->natil', Rf, RH, BR[c_].T @ BR[b_])); t1 = tw(np.einsum('ji,njk,natkl->natil', BR[a_], qc, Ru)); chest = fr(R, S1); cp = p[:, S1]
    def inside(q, r): z = np.einsum('nji,natj->nati', chest, q - cp[:, None, None]) + Bp[S1] - C0; k = np.sqrt((z[..., 0] / (DIM[0] + r)) ** 2 + (z[..., 1] / (DIM[1] + r)) ** 2); return np.maximum(0, 1 - k) * (z[..., 2] < 1.36)
    ins = sum(inside(K + (H - K) * k, .045) for k in (.0, .35, .7, .95)) + inside(O[..., None, :] + u * l1 * .7, .03); deg = np.degrees; c = over(deg(side), 8, 14) + over(deg(side), 23, 5) * 3 + over(deg(flex), 15, 22) + over(deg(flex), 34, 6) * 3 + over(deg(t2), 45, 30) + over(deg(t2), 80, 12) * 2 + over(deg(t1), 50, 30) + over(deg(t1), 85, 12) * 2 + 60 * ins + 300 * ins ** 2 + want * (1 - np.cos(th)) + (far[..., None] * 200) ** 2
    return c, dict(side=side, flex=flex, fore=t2, upper=t1, inside=ins, far=np.broadcast_to(far[..., None], side.shape), Ru=Ru, Rf=Rf, K=K)
def path(C, a, th, wa, wt, ends=None):
    """Cheapest smooth way through C (n,a,t); a circular (radians), th open."""
    n = len(C); da = np.abs((a[:, None] - a[None] + math.pi) % (2 * math.pi) - math.pi); A = wa * np.degrees(da) ** 2 + 1e3 * (da > .8); B = wt * np.degrees(th[:, None] - th[None]) ** 2; C = C.copy()
    for f, st in (ends or {}).items(): m = np.full(C.shape[1:], 1e6); m[np.abs((a - st[0] + math.pi) % (2 * math.pi) - math.pi).argmin(), np.abs(th - st[1]).argmin()] = 0; C[f] = m
    V_ = C[0]; bk = []
    for f in range(1, n): q = V_[None] + A[:, :, None]; i = q.argmin(1); m = np.take_along_axis(q, i[:, None], 1)[:, 0]; q2 = m[:, None, :] + B[None]; k = q2.argmin(2); V_ = np.take_along_axis(q2, k[..., None], 2)[..., 0] + C[f]; bk.append((i, k))
    o = [np.unravel_index(V_.argmin(), V_.shape)]
    for i, k in bk[::-1]: x, y = o[-1]; y0 = k[x, y]; o.append((i[x, y0], y0))
    o = np.array(o[::-1]); return np.unwrap(a[o[:, 0]]), th[o[:, 1]], float(V_.min()) / n
def soft(x, sig, loop, x0=None, x1=None):
    """Low pass; ends given: they stay exactly there."""
    if loop: k = round((x[-1] - x[0]) / (2 * math.pi)) * 2 * math.pi; n = len(x) - 1; r = np.arange(n + 1) / n * k; y = x - r; y = np.r_[gaussian_filter1d(y[:-1], sig, mode='wrap')]; return np.r_[y, y[0]] + r
    n = len(x); y = np.r_[2 * x[0] - x[8:0:-1], x, 2 * x[-1] - x[-2:-10:-1]]; y = gaussian_filter1d(y, sig)[8:-8]; t = np.arange(n); return y + (0 if x0 is None else (x0 - y[0]) * np.exp(-t / 3.)) + (0 if x1 is None else (x1 - y[-1]) * np.exp(-(n - 1 - t) / 3.))
ST = {}; LOG = {}
POLE = dict(R=unit(np.array([-.62, .42, -.66])), L=unit(np.array([.62, .42, -.66])))
def arms(name, R, root, ps, b, loop=False, edge=None, stand=False, poles=None, want=.8, sig=1.3, wa=.010, wt=.010, off=0.):
    """R, root: the body with its shoulders; ps (n,3): middle of the right fist; b (n,3): blade. edge (n): how much the edge must lead there. The clip starts and ends in the stand's grip unless it is a loop. Sets arms, hands and sword."""
    n = len(R); b = unit(b); p = fk(R, root); A = np.radians(np.arange(0, 360, 6.)); TH = np.radians(np.arange(-100, 101, 5.)); pole = {s: unit(ein(fr(R, S1), np.broadcast_to((poles or POLE)[s], (n, 3)))) for s in 'LR'}; first = stand or not ST; S = frames(b, ST['x'] if not first else np.cross(b[0], X))
    ends = {} ; endL = {}
    def ang(f): x = S[f].T @ ST['x']; return math.atan2(-x[2], x[0])
    if not (loop or first): ends = {0: (ang(0), ST['R']), n - 1: (ang(n - 1), ST['R'])}; endL = {0: (ST['phi'], ST['L']), n - 1: (ST['phi'], ST['L'])}
    if off is None: ends.pop(n - 1, 0); endL.pop(n - 1, 0)
    if loop: ends, endL = {}, {}
    cyc = (lambda x: np.concatenate([x[:-1], x[:-1], x])) if loop else (lambda x: x); cut = (lambda x: x[n - 1:2 * n - 1]) if loop else (lambda x: x)
    M = S[:, None] @ RY(A)[None]; RH = M @ K_R.T; T = ps[:, None] - ein(RH, O_R); C, _ = price('R', R, p, RH, T, TH, pole['R'], want)
    if edge is not None: v = np.gradient(ps + b * .9, axis=0); v = unit(v - (v * b).sum(1)[:, None] * b); C += (edge[:, None] * (1 - (M[..., 0] * v[:, None]).sum(-1) ** 2) * 6)[..., None]
    if not first and loop: x = np.einsum('naji,j->nai', M, ST['x']); C += (1 - x[..., 0])[..., None] * .3
    rho, thR, cR = path(cyc(C), A, TH, wa, wt, ends); rho, thR = cut(rho), cut(thR); q = lambda x, a, k=1.: soft(x, sig * k, loop, *((None, None) if not a or loop else (x[0] + (a[0] - x[0] + math.pi) % (2 * math.pi) - math.pi, None if off is None else x[-1] + (a[1] - x[-1] + math.pi) % (2 * math.pi) - math.pi)))
    rho = q(rho, ends and (ends[0][0], ends[n - 1][0] if off is not None else 0)); thR = q(thR, ends and (ST['R'], ST['R'])); Sw = S @ RY(rho); RHr = Sw @ K_R.T; c, o = price('R', R, p, RHr[:, None], (ps - ein(RHr, O_R))[:, None], thR[:, None, None], pole['R'], want); R[:, SWD], R[:, HR] = Sw, RHr; R[:, ix['B_R_UpperArm']], R[:, ix['B_R_Forearm']] = o['Ru'][:, 0, 0], o['Rf'][:, 0, 0]; LOG[name, 'R'] = (c, o)
    M = Sw[:, None] @ np.swapaxes(K_L @ RY(A), 1, 2)[None]; T = (ps + b * LEFT)[:, None] - ein(M, O_L); C, _ = price('L', R, p, M, T, TH, pole['L'], want); phi, thL, cL = path(cyc(C), A, TH, wa * 3, wt, endL); phi, thL = cut(phi), cut(thL); phi = q(phi, endL and (ST['phi'], ST['phi']), 1.5); thL = q(thL, endL and (ST['L'], ST['L']))
    RHl = Sw @ np.swapaxes(K_L @ RY(phi), 1, 2); c, o = price('L', R, p, RHl[:, None], (ps + b * LEFT - ein(RHl, O_L))[:, None], thL[:, None, None], pole['L'], want); R[:, HL] = RHl; R[:, ix['B_L_UpperArm']], R[:, ix['B_L_Forearm']] = o['Ru'][:, 0, 0], o['Rf'][:, 0, 0]; LOG[name, 'L'] = (c, o)
    if first: ST.update(x=Sw[0][:, 0].copy(), R=float(thR[0]), L=float(thL[0]), phi=float(phi[0] % (2 * math.pi)))
    LOG[name, 'phi'] = np.degrees(phi); return R
def report(name):
    for s in 'RL':
        c, o = LOG[name, s]; d = lambda k: f"{np.degrees(o[k]).min():.0f}..{np.degrees(o[k]).max():.0f}"; print(f"   {name} {s}: side {d('side')} flex {d('flex')} forearm {d('fore')} upper {d('upper')} in trunk {o['inside'].max():.2f} too far mm {o['far'].max() * 1000:.0f} worst frame {int(c.max((1, 2)).argmax())} cost {c.max():.1f}")
    print('   left fist round the grip', LOG[name, 'phi'].min().round(), LOG[name, 'phi'].max().round())
def table(name):
    for f in range(len(LOG[name, 'phi'])): print(f'{f:3d}', *(s + ' ' + ' '.join(f"{k} {np.degrees(LOG[name, s][1][k][f, 0, 0]):+4.0f}" for k in ('side', 'flex', 'fore', 'upper')) + f" in {LOG[name, s][1]['inside'][f, 0, 0]:.2f} far {1000 * LOG[name, s][1]['far'][f, 0, 0]:.0f} cost {LOG[name, s][0][f, 0, 0]:5.1f} |" for s in 'RL'), f"phi {LOG[name, 'phi'][f]:.0f}")
