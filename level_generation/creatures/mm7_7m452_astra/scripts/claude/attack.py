"""The blow from a donor's whole body: hips, trunk, feet, both hands and the shaft's way come from the clip, laid on the goblin, joined to his stand at both ends.
attack.py <key> [out.npz]; numbers per donor in attack.json (time map, turn, depth of the crouch, spacing of the hands)."""
from solve import *
import json
from kit import clips as load_clips
ROLL = np.radians(30)      # the blade sits 30 degrees round the wood from the axis Y of its joint (wear_b.py)
D180 = np.diag([-1., -1., 1.]); T = json.loads((Path(__file__).with_name('attack.json')).read_text())
def donor(key):
    d = np.load(P / f'work/claude/donors/{key}.npz'); n = [str(x).replace('Bip01 ', 'B_').replace(' ', '_') for x in d['names']]; q = np.eye(3) if key[:2] in ('wa', 'go') else D180; return {m: d['p'][:, i] @ q.T for i, m in enumerate(n)}, {m: q @ d['R'][:, i] for i, m in enumerate(n)}, d['t']
def path(t, q, k='pchip'):
    from scipy.interpolate import PchipInterpolator as PC
    a = A(q, float); return PC(a[:, 0], a[:, 1:])(np.clip(t, a[0, 0], a[-1, 0])) if a.shape[1] > 2 else PC(a[:, 0], a[:, 1])(np.clip(t, a[0, 0], a[-1, 0]))
def respeed(ax, a, b, hit, sig):
    """the shaft runs the same way from frame a to b, but its turn is spread evenly over the frames; where it stands at the hit stays"""
    from scipy.interpolate import interp1d
    s_ = np.r_[0, np.cumsum(np.arccos((ax[1:] * ax[:-1]).sum(1).clip(-1, 1)))]; v = np.diff(s_); new = v.copy()
    for lo, hi in ((a, hit), (hit, b)):
        q = v[lo:hi]; new[lo:hi] = q
    w = gf(v, sig, mode='nearest'); k = np.arange(len(v)); m = S(a - 1, a + 1, k) * S(b + 1, b - 1, k); new = v * (1 - m) + w * m
    new[:hit] *= s_[hit] / new[:hit].sum(); new[hit:] *= (s_[-1] - s_[hit]) / new[hit:].sum(); t = np.r_[0, np.cumsum(new)]; f = np.arange(len(ax)); fine = np.linspace(0, len(ax) - 1, 40 * len(ax)); from scipy.spatial.transform import Slerp
    A_ = un(np.stack([interp1d(f, ax[:, i], kind='cubic')(fine) for i in range(3)], 1)); sf = np.r_[0, np.cumsum(np.arccos((A_[1:] * A_[:-1]).sum(1).clip(-1, 1)))]; sf *= s_[-1] / sf[-1]; return un(np.stack([np.interp(t, sf, A_[:, i]) for i in range(3)], 1))
def loop(x, weak, w=.003, lam=6.):
    """the smoothest way (least change of acceleration) through the frames outside `weak`; inside it the old places only pull a little"""
    n = len(x); W = np.ones(n); W[weak[0]:weak[1] + 1] = w; W[:weak[0] - 3] = 1e3; W[weak[1] + 4:] = 1e3; D = np.diff(np.eye(n), 3, axis=0); return np.linalg.solve(np.diag(W) + lam * w * D.T @ D, W[:, None] * x)
def build(key, stand, B, dur=1.6, fps=30, over=None):
    c = {**T['all'], **T[key], **(over or {})}; p, R, dt = donor(key); n = round(dur * fps) + 1; t = np.arange(n) / fps; u = path(t, c['time']); I = lambda a: np.stack([np.interp(u, dt, a[:, i]) for i in range(a.shape[1])], 1); g = {m: I(q) for m, q in p.items()}
    s = Body(n, B); s.rollsoft = 3.4; s.easy = c['easy'] if 'easy' in c else s.easy; r0, p0 = stand; J = lambda j: IX[j]; leg = s.L('B_L_Thigh', 'B_L_Calf') + s.L('B_L_Calf', 'B_L_Foot'); dl = np.linalg.norm(p['B_L_Thigh'][0] - p['B_L_Calf'][0]) + np.linalg.norm(p['B_L_Calf'][0] - p['B_L_Foot'][0]); sc = leg / dl; yw = rz(path(t, c['yaw']) if isinstance(c['yaw'], list) else np.full(n, c['yaw'])); turn = lambda a: np.einsum('nij,nj->ni', yw, a)
    fix = g['B_R_Foot'][:1] * [1, 1, 0]; G = {m: turn((q - fix) * sc) for m, q in g.items()}; plant = p0[J('B_R_Foot')] * [1, 1, 0]
    x = un(G['B_L_Thigh'] - G['B_R_Thigh']); up = un(G['B_Spine1'] - G['B_Pelvis']); pel = np.stack([x, np.cross(un(up - x * dot(up, x)), x), un(up - x * dot(up, x))], -1); x = un(G['B_L_Clavicle'] - G['B_R_Clavicle']); up = un(G['B_Neck'] - G['B_Spine1']); up = un(up - x * dot(up, x)); chest = np.stack([x, np.cross(up, x), up], -1)
    w = S(0, c['in'], t) * S(dur, c['out'], t); mixR = lambda a, j, k=w: slerp(np.broadcast_to(r0[J(j)], (n, 3, 3)), a, k); lean = Ro.from_matrix(chest).as_rotvec(); tw_ = path(t, c['twist']); chest = rz(tw_) @ rx(path(t, c['bow'])) @ Ro.from_rotvec(lean * path(t, c['fold'])[:, None]).as_matrix(); pel = Ro.from_rotvec(Ro.from_matrix(pel).as_rotvec() * path(t, c['hips'])[:, None]).as_matrix()
    if c.get('bodysoft'): pel, chest = smooth_rot(rz(tw_ * .55) @ pel, c['bodysoft']), smooth_rot(chest, c['bodysoft'])
    root = (G['B_L_Thigh'] + G['B_R_Thigh']) / 2; hz = leg + .084; root = root * [1, 1, 0] * A([1, 1, 0]) + plant + Z * (hz - (hz - root[:, 2:]) * path(t, c['crouch'])[:, None]); root += path(t, c['root'])
    look = np.tile(np.eye(3), (n, 1, 1)); head = slerp(chest, look @ rx(path(t, c['nod'])), c['gaze'])
    s.trunk(mixR(pel, 'B_Pelvis'), mixR(chest, 'B_Spine2'), p0[J('B_Pelvis')] + (root - p0[J('B_Pelvis')]) * w[:, None], mixR(head, 'B_Head'))
    # shaft: the donor's weapon axis lies fixed in his upper hand; its place is taken from the shoulders, by the length of the arm
    lo, hi = c['hands']; hr = R[f'B_{hi}_Hand']; dv = un(p[f'B_{hi}_Hand'] - p[f'B_{lo}_Hand']); near = np.linalg.norm(p[f'B_{hi}_Hand'] - p[f'B_{lo}_Hand'], axis=1); near = near < near.min() + c['near']; ax_ = un(np.einsum('nji,nj->ni', hr, dv)[near].mean(0)); ax = un(np.einsum('nij,j->ni', hr, ax_)); ax_ = un(A(c['axis'])) if 'axis' in c else ax_; ax = un(np.einsum('nij,j->ni', hr, ax_)); print(key, 'shaft in the hand', ax_.round(2), 'off the line of the hands', np.degrees(np.arccos(dot(ax, dv)[near].clip(-1, 1))).max().round(1)); ax = un(turn(I(ax))); ax = np.einsum('nij,nj->ni', rz(path(t, c['swing'])), ax); arm = (s.L('B_L_UpperArm', 'B_L_Forearm') + s.L('B_L_Forearm', 'B_L_Hand') + GRIP) / (sc * (np.linalg.norm(p['B_L_UpperArm'][0] - p['B_L_Forearm'][0]) + np.linalg.norm(p['B_L_Forearm'][0] - p['B_L_Hand'][0]) + GRIP))
    if lo == 'R': ax = ax * 1
    mid = (G['B_L_UpperArm'] + G['B_R_UpperArm']) / 2; mine = (s.at('B_L_UpperArm') * 0 + 0); cl = [s.set(f'B_{k}_UpperArm', np.eye(3)) for k in 'LR']; mine = (s.p[:, J('B_L_UpperArm')] + s.p[:, J('B_R_UpperArm')]) / 2; ax = np.einsum('nij,nj->ni', rz(tw_), ax); low = mine + np.einsum('nij,nj->ni', rz(tw_), (G[f'B_{lo}_Hand'] - mid) * arm * c['reach'] + path(t, c['shift']))
    if 'pitch' in c: ax = un(np.einsum('nij,nj->ni', Ro.from_rotvec(un(np.cross(ax, Z)) * np.radians(path(t, c['pitch']))[:, None]).as_matrix(), ax))
    if c.get('aim'):      # way back after the follow-through, given directly: aim of the shaft and place of the rear hand
        t0, t1 = c['aimin']; wa = S(t0, t1, t)[:, None]; ax = un(ax * (1 - wa) + un(path(t, c['aim'])) * wa); low = low * (1 - wa) + path(t, c['grip']) * wa
    span0 = np.linalg.norm(p0[J('B_R_Hand')] + r0[J('B_R_Hand')] @ A([0, GRIP, PAD]) - p0[J('Sword')]); span = path(t, c['span']); sh = low
    a0, sh0 = r0[J('Sword')][:, 0], p0[J('Sword')]; ws = S(0, c['in'], t) * S(dur, c['out'], t); q = Ro.from_matrix(align(np.broadcast_to(a0, (n, 3)), ax)).as_rotvec(); ax = np.einsum('nij,j->ni', Ro.from_rotvec(q * ws[:, None]).as_matrix(), a0); sh = sh0 + (sh - sh0) * ws[:, None]; span = span0 + (span - span0) * ws; ax = un(gf(ax, c['soft'], axis=0, mode='nearest') * ws[:, None] + a0 * 0 + ax * (1 - ws)[:, None]); sh = gf(sh, .8, axis=0, mode='nearest') * ws[:, None] + sh * (1 - ws)[:, None]
    if c['spread']: ax = respeed(ax, *c['spread'])
    # the edge leads: across the shaft, along the way of the hook
    tip = sh + ax * 1.0; vel = np.gradient(tip, axis=0) * fps; e = vel - ax * dot(vel, ax); m = S(1.2, 4.0, nrm(e)[:, 0]); e0 = np.einsum('nij,j->ni', align(np.broadcast_to(a0, (n, 3)), ax), r0[J('Sword')][:, 1]); cut = path(t, c['edge']); ref = e0; c2 = np.cross(ax, ref); th = np.arctan2((e * c2).sum(1), (e * ref).sum(1)); k = int(np.argmax(nrm(e)[:, 0])); th = (th - ROLL + np.pi) % (2 * np.pi) - np.pi; roll = gf(th[k] * cut, 1., mode='nearest'); edge = np.cos(roll)[:, None] * ref + np.sin(roll)[:, None] * c2; HIT = float(th[k]); print('roll of the blade at its fastest', np.degrees(th[k]).round(0), 'frame', k)
    s.p[:, J('Sword')] = sh; s.r[:, J('Sword')] = np.stack([ax, edge, np.cross(ax, edge)], -1); poles = {}
    for k in 'LR':
        q = G[f'B_{k}_Forearm'] - (G[f'B_{k}_UpperArm'] + G[f'B_{k}_Hand']) / 2; old = p0[J(f'B_{k}_Forearm')] - (p0[J(f'B_{k}_UpperArm')] + p0[J(f'B_{k}_Hand')]) / 2; v = un(q) * w[:, None] + un(old) * (1 - w)[:, None] + path(t, c['elbow' + k]); poles[k] = un(gf(v, 1.2, axis=0, mode='nearest'))
    def roll0(k): h = r0[J(f'B_{k}_Hand')][:, 1]; e_ = r0[J('Sword')]; return np.arctan2(h @ np.cross(e_[:, 0], e_[:, 1]), h @ e_[:, 1])
    # both arms must reach: the shoulder blades go along, then the shaft is drawn in just as far as the shorter arm needs, softly in time
    if c.get('hold'):      # the rear hand holds the wood: the shaft rolls with that hand; it takes a new hold only in the two windows, with open fingers
        gl = s.grips(sh, ax, e0, span, poles, first={k: roll0(k) for k in 'LR'}, last={k: roll0(k) for k in 'LR'}, soft=c['handsoft'], slip=c['holdslip'])['L'][2]; h0, h1, h2, h3 = c['hold']; kh = round(.8 * fps); d0 = gl[0]; dh = gl[kh] - HIT; dh = d0 + (dh - d0 + np.pi) % (2 * np.pi) - np.pi; de = gl[-1] - 0.; de = de + 2 * np.pi * np.round((dh - de) / (2 * np.pi)); dl = d0 + (dh - d0) * S(h0, h1, t) + (de - dh) * S(h2, h3, t); roll = gl - dl; print('rear hand takes a new hold by', np.degrees(dh - d0).round(0), 'and', np.degrees(de - dh).round(0), 'deg; roll of the hand', np.degrees(gl[::4]).round(0)); edge = np.cos(roll)[:, None] * e0 + np.sin(roll)[:, None] * np.cross(ax, e0); s.r[:, J('Sword')] = np.stack([ax, edge, np.cross(ax, edge)], -1); s.leftroll = dl
    def G_():
        o = s.grips(sh, ax, edge if c['stiff'] else None, span, poles, first={k: roll0(k) for k in 'LR'}, last={k: roll0(k) for k in 'LR'}, soft=c['handsoft'], slip=c['slip'])
        if c.get('hold'): y = np.cos(dl)[:, None] * edge + np.sin(dl)[:, None] * np.cross(ax, edge); hm = np.stack([ax, y, np.cross(ax, y)], -1); o['L'] = (sh - hm @ A([0, GRIP, -PAD]), hm, dl)
        return o
    h = G_(); full = {k: s.L(f'B_{k}_UpperArm', f'B_{k}_Forearm') + s.L(f'B_{k}_Forearm', f'B_{k}_Hand') for k in 'LR'}
    for k in 'LR': s.set(f'B_{k}_Clavicle', s.r[:, J('B_Spine2')]); s.set(f'B_{k}_UpperArm', np.eye(3)); s.clavicle(k, h[k][0], path(t, c['blade'])[:, None], c['bladelim'])
    s.locked = True      # set once and eased; a second call after the easing made the shoulder jump 7 cm in the first and last frame
    for k in 'LR': cl_ = J(f'B_{k}_Clavicle'); s.r[:, cl_] = slerp(np.broadcast_to(r0[cl_], (n, 3, 3)), s.r[:, cl_], w); s.set(f'B_{k}_UpperArm', np.eye(3))
    tot = np.zeros((n, 3)); m_ = 0.
    for rnd in range(10):
        off = np.zeros((n, 3))
        for q_ in range(40):
            for k in 'LR': v = h[k][0] + off - s.p[:, J(f'B_{k}_UpperArm')]; d = nrm(v); off -= v / d * np.maximum(0, d - full[k] * .972)
        if nrm(off).max() < .002: break
        m_ = nrm(off).max(); off = gf(off, 1.1, axis=0, mode='nearest') * 1.12 * (w > 0)[:, None]; sh = sh + off; tot += off; h = G_()
    for lp in c['loop'] or []: T_ = 1.15; new = un(loop(sh + ax * T_, *lp) - sh); q = align(ax, new); edge = np.einsum('nij,nj->ni', q, edge); ax = new; s.r[:, J('Sword')] = np.stack([ax, edge, np.cross(ax, edge)], -1)
    if c['loop']: h = G_()
    s.p[:, J('Sword')] = sh; print('shaft drawn in by', nrm(tot).max().round(3), 'at frame', int(nrm(tot).argmax()), 'left', round(float(m_), 3))
    for k in 'LR': s.arm(k, h[k][0], h[k][1], poles[k]); s.fingers(k)
    # feet: the right stays, the left steps when the donor's does
    for k, sg in (('L', 1), ('R', -1)):
        f0 = p0[J(f'B_{k}_Foot')]; ft = G[f'B_{k}_Foot']; toe = G[f'B_{k}_Toe0'] - ft; st = path(t, c['step' + k]); goal = A(c['foot' + k]); f = f0 + (goal - f0) * st[:, None]; lift = path(t, c['lift' + k]); f[:, 2] = .084 + lift; yaw0 = np.degrees(np.arctan2(r0[J(f'B_{k}_Foot')][0, 1], -r0[J(f'B_{k}_Foot')][1, 1])) * -1; yaw0 = np.degrees(np.arctan2(-r0[J(f'B_{k}_Foot')][0, 1] * -1, -r0[J(f'B_{k}_Foot')][1, 1] * -1)); base = r0[J(f'B_{k}_Foot')]; tr = rz(path(t, c['turn' + k])) @ base @ rx(path(t, c['heel' + k])); ball = s.B[J(f'B_{k}_Toe0')] - s.B[J(f'B_{k}_Foot')]; ball = r0[J(f'B_{k}_Foot')].T @ (p0[J(f'B_{k}_Toe0')] - p0[J(f'B_{k}_Foot')]); up_ = path(t, c['heel' + k]); f = f + np.einsum('nij,j->ni', rz(path(t, c['turn' + k])) @ base, ball) - np.einsum('nij,j->ni', tr, ball) if c.get('ball', 1) else f
        a = s.at(f'B_{k}_Thigh'); pole = un(np.einsum('nij,j->ni', tr, -Y) * [1, 1, 0]) + path(t, c['knee' + k]); s.leg(k, f, tr, pole); s.set(f'B_{k}_Toe0', rz(path(t, c['turn' + k])) @ r0[J(f'B_{k}_Toe0')])      # the toes stay flat when the heel comes up
    s.skirt(); s.tail(); s.r[[0, -1]] = r0; n = len(s.r); e_ = np.maximum(S(n - 11, n - 1, np.arange(n)), 1 - S(0, 5, np.arange(n)))
    for m, i_ in IX.items():
        if any(q in m for q in ('UpperArm', 'Forearm')): s.r[:, i_] = slerp(s.r[:, i_], np.tile(r0[i_], (n, 1, 1)), e_)
    s.r[[0, -1]] = r0; s.p[[0, -1]] = p0; return s, t
if __name__ == '__main__':
    key = sys.argv[1]; r0, p0 = [x[0] for x in load_clips(P / 'work/claude/clips1.npz')['Standing']]; s, t = build(key, (r0, p0), skel.rest()); o = sys.argv[2] if len(sys.argv) > 2 else P / f'work/claude/try_{key}.npz'; np.savez(o, **{'Attack|R': s.r, 'Attack|p': s.p, 'Attack|s': t})
