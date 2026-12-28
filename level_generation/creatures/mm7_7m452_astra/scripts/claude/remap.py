"""Step 7: the clips of the first round on the new rest skeleton (shoulders, hands). Trunk and legs keep their turns; every hand that held the wood holds it again with the real
grip, the free hand keeps its way and is half open. work/claude/clips0.npz -> clips1.npz. Prints which hand holds in which frames."""
from solve import *
import json
from scipy.interpolate import PchipInterpolator as PC
GO, PO = .077, .048; g = np.load(P / 'work/claude/clips0.npz'); OLDB = skel.B0; hs = np.load(P / 'work/claude/handshape.npz'); T_ = np.radians(6); TL = A([[np.cos(T_), -np.sin(T_), 0], [np.sin(T_), np.cos(T_), 0], [0, 0, 1]]); MZ = np.diag([1., 1, -1])
def openhand(u, thumb=.35, n=1):
    """local finger turns that open the closed hand by the share u (0 = round the wood, 1 = the relaxed flat hand)"""
    o = {}
    for k in 'LR':
        for i in range(5):
            for j in (1, 2, 3): R = hs[f'R{i}{j}'] @ TL.T; q = Ro.from_matrix(R.T).as_rotvec() * (thumb if i == 0 else u * [0, .92, 1, 1.05, 1.1][i]); L = Ro.from_rotvec(q).as_matrix(); o[f'B_{k}_Finger{i}{j}'] = L if k == 'L' else MZ @ L @ MZ
    return o
def natural(b, k, h, u, lim):
    """a free hand hangs on in the line of its forearm: the wrist bends at most lim degrees"""
    i = f'B_{k}_'; f = un(b.p[:, IX[i + 'Hand']] - b.p[:, IX[i + 'Forearm']]); y = h[:, :, 1]; a = np.degrees(np.arccos((f * y).sum(1).clip(-1, 1))); q = Ro.from_matrix(align(y, f)).as_rotvec() * (np.maximum(0, a - lim) / np.maximum(a, 1e-6))[:, None]; h2 = Ro.from_rotvec(q).as_matrix() @ h; h2 = smooth_rot(h2, 1.); return slerp(h2, h, u), a
LIM = {'Walking': 12, 'Jog': 14, 'Hit': 25, 'Death': 30, 'Dead': 30, 'Fidget': 30}
def fall(b, c, rel=9, land=20):
    """the billhook in the fall: it stays in the left hand until the arm is thrown up, then drops in an arc and turns over to where it lies"""
    n = b.n; j, l = IX['Sword'], IX['B_L_Hand']; R1, p1 = b.r[-1, j].copy(), b.p[-1, j].copy(); dR = b.r[0, l].T @ b.r[0, j]; dp = b.r[0, l].T @ (b.p[0, j] - b.p[0, l]); m = np.arange(n)
    hR = b.r[:, l] @ dR; hp = b.p[:, l] + np.einsum('nij,j->ni', b.r[:, l], dp); v0 = (hp[rel] - hp[rel - 1]) * .8; T_ = land - rel; q = Ro.from_matrix(hR[rel].T @ R1).as_rotvec(); mid = (hp[rel] + p1) / 2
    for i in range(rel + 1, n):
        u = min(1, (i - rel) / T_); x = hp[rel] + (p1 - hp[rel]) * u; z0, z1 = hp[rel][2], p1[2]; x[:2] = hp[rel][:2] + (p1 - hp[rel])[:2] * (1 - (1 - u) ** 1.3); x[2] = z0 + (z1 - z0) * u ** 2 + v0[2] * T_ * u * (1 - u) ** 2; bounce = .045 * np.sin(np.pi * min(1, (i - land) / 5)) if land < i < land + 5 else 0; b.p[i, j] = x + Z * bounce; b.r[i, j] = hR[rel] @ Ro.from_rotvec(q * S(0, 1, u)).as_matrix() @ (Ro.from_rotvec([0, np.radians(4) * bounce / .045, 0]).as_matrix())
    b.r[:rel + 1, j] = hR[:rel + 1]; b.p[:rel + 1, j] = hp[:rel + 1]
import os
ARM = (skel.UP + skel.LO) / .573                                               # the free hand keeps its way about the shoulder, on the shorter arm of the sprite
SPAN = float(os.environ.get('SPAN', '.320'))
ST = json.loads(Path(__file__).with_name('stance.json').read_text())
def stance(c, r, p):
    """the upright stand of the sprite (stance.json): chest and head go back over the hips, feet and knees closer, the shaft lies a little flatter. Standing, Fidget and Hit keep it all the way, Death leaves it as he falls"""
    n = len(r); w = {'Standing': np.ones(n), 'Fidget': np.ones(n), 'Hit': np.ones(n), 'Death': 1 - S(0, 14, np.arange(n))}.get(c)
    if w is None: return r, p
    i_ = np.arange(n); u = w * {'Hit': 1 - .85 * S(1, 6, i_) * S(22, 13, i_), 'Fidget': 1 - .55 * S(6, 26, i_) * S(108, 88, i_)}.get(c, 1.)      # u: back and head; where the clip itself leans back, less of it
    r, p = r.copy(), p.copy(); b = Body(n); b.r[:] = r; b.p[:] = p; hip = IX['B_Pelvis']; b.p[:, hip] = p[:, hip] + w[:, None] * A(ST['hips']); b.r[:, hip] = rx(-ST['pelvis'] * w) @ r[:, hip]
    for m, a in ST['back'].items(): b.set(m, rx(-a * u) @ r[:, IX[m]])
    for m in ('B_L_Clavicle', 'B_R_Clavicle'): b.set(m, rx(-ST['back']['B_Spine2'] * u) @ r[:, IX[m]])
    for m in ('B_Head', 'HairRoot', 'HairTip'): b.set(m, r[:, IX[m]])
    for k in 'LR':
        i = f'B_{k}_'; f = p[:, IX[i + 'Foot']]; q = ST['foot' + k]; mid = (p[:, IX[i + 'Thigh']] + f) / 2; pole = un(p[:, IX[i + 'Calf']] - mid) + w[:, None] * A(ST['knee' + k]); toe = r[:, IX[i + 'Toe0']]; b.leg(k, f + w[:, None] * A([q[0], q[1], 0]), rz(q[2] * w) @ r[:, IX[i + 'Foot']], pole); b.set(i + 'Toe0', rz(q[2] * w) @ toe)
    b.skirt(); sw = IX['Sword']; o = p[:, sw]; E = Ro.from_rotvec(np.outer(np.radians(ST['shaft']) * w, Y)).as_matrix()
    for m in ('Sword', 'B_L_Hand', 'B_R_Hand'): i = IX[m]; b.p[:, i] = o + np.einsum('nij,nj->ni', E, p[:, i] - o) + w[:, None] * A(ST['hold']); b.r[:, i] = E @ r[:, i]
    for m in ('UpperArm', 'Forearm'):
        for k in 'LR': i = IX[f'B_{k}_{m}']; b.p[:, i] = p[:, i] + w[:, None] * A(ST['elbow' + k])
    return b.r, b.p
def convert(c, free=.42):
    r, p = stance(c, g[c + '|R'].astype(float), g[c + '|p'].astype(float)); n = len(r); b = Body(n); b.loop = c in ('Standing', 'Walking', 'Jog'); b.rollsoft = 2.6 if c == 'Death' else 1.8; b.r[:] = r; b.p[:] = p; hold = {}
    for m in ('B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head', 'HairRoot', 'HairTip', 'B_L_Clavicle', 'B_R_Clavicle'): b.set(m, r[:, IX[m]])
    if c == 'Fidget':                       # the shaft leans past the head instead of standing before the face; while he waits he looks round slowly
        t_ = np.arange(n) / 30; up_ = S(.45, .95, t_) * S(3.55, 3.05, t_); E = Ro.from_rotvec(np.outer(np.radians(-26) * up_, Y)).as_matrix(); lh, sw = IX['B_L_Hand'], IX['Sword']; piv = p[:, lh] + r[:, lh] @ A([0, GO, -PO]); p[:, sw] = piv + np.einsum('nij,nj->ni', E, p[:, sw] - piv); r[:, sw] = E @ r[:, sw]; p[:, lh] = piv + np.einsum('nij,nj->ni', E, p[:, lh] - piv); r[:, lh] = E @ r[:, lh]; p[:, [lh, sw]] += up_[:, None, None] * A([0, -.022, 0]); b.r[:, sw], b.p[:, sw] = r[:, sw], p[:, sw]
        yaw = PC([0, .9, 1.45, 1.95, 2.5, 3.1, 3.8], [0, 0, 20, 20, -12, 0, 0])(t_); nod = PC([0, .9, 1.6, 2.4, 3.1, 3.8], [0, 0, 3, -2, 0, 0])(t_)
        for m, q in (('B_Neck', .4), ('B_Head', 1.)): b.set(m, rz(yaw * q) @ rx(nod * q) @ r[:, IX[m]])
        for m in ('HairRoot', 'HairTip'): b.set(m, rz(yaw) @ rx(nod) @ r[:, IX[m]])
    ax, o = r[:, IX['Sword'], :, 0], p[:, IX['Sword']]
    if c in ('Walking', 'Jog', 'Hit', 'Death'):          # one hand carries: the billhook comes up with that hand, by the share the arm got shorter; where the other hand still holds too, it stays
        w, h = p[:, IX['B_R_Hand']], r[:, IX['B_R_Hand']]; go = w + h @ A([0, GO, PO]); on = np.linalg.norm(go - o - ax * ((go - o) * ax).sum(1)[:, None], axis=1) < .012; fr_ = np.arange(n); d_ = np.array([np.abs(np.flatnonzero(on) - i).min() if on.any() else 99 for i in fr_]); one = S(0, 7, d_.astype(float))
        b.set('B_L_UpperArm', b.r[:, IX['B_L_Clavicle']]); sh = b.p[:, IX['B_L_UpperArm']]; mv = ((sh - p[:, IX['B_L_Hand']]) * (1 - ARM * (.975 if c == 'Walking' else 1))) * one[:, None]; p[:, [IX['Sword'], IX['B_L_Hand']]] += mv[:, None]; b.p[:, IX['Sword']] = p[:, IX['Sword']]; o = p[:, IX['Sword']]; print('   ', c, 'billhook up with the hand mm', (mv[:, 2].min() * 1e3).round(0), (mv[:, 2].max() * 1e3).round(0), 'both hold in', fr_[on])
    for k, sg in (('L', 1), ('R', -1)):
        i = f'B_{k}_'; h, w = r[:, IX[i + 'Hand']], p[:, IX[i + 'Hand']]; go = w + h @ A([0, GO, -sg * PO]); t = ((go - o) * ax).sum(1); on = np.linalg.norm(go - o - ax * t[:, None], axis=1); hold[k] = on < .012; hold[k] = np.arange(n) < 9 if c == 'Death' and k == 'L' else hold[k]; hold[k] = np.ones(n, bool) if c == 'Fidget' else hold[k]; b.set(i + 'UpperArm', b.r[:, IX[i + 'Clavicle']]); sh = b.p[:, IX[i + 'UpperArm']]; so = p[:, IX[i + 'UpperArm']]; u = gf(hold[k].astype(float), 1.) if not hold[k].all() else np.ones(n); wn = (go - h @ A([0, GRIP, -sg * PAD])) * u[:, None] + (sh + (w + (sh - so) * .9 - sh) * ARM) * (1 - u[:, None]); pole = p[:, IX[i + 'Forearm']] - (so + w) / 2; 
        if c == 'Fidget' and k == 'R':      # both hands stay on the wood: the right one keeps its place above the left, which slides up, while the billhook leans on the shoulder
            jr, js = IX['B_R_Hand'], IX['Sword']; e_ = b.r[0, js]; hy = r[0, jr][:, 1]; al = np.arctan2(hy @ np.cross(e_[:, 0], e_[:, 1]), hy @ e_[:, 1]); s0 = float(((p[0, jr] + r[0, jr] @ A([0, GO, PO]) - p[0, js]) @ e_[:, 0])); span = s0 + (SPAN - s0) * up_; b.locked = True
            G_ = b.grips(b.p[:, js], b.r[:, js, :, 0], b.r[:, js, :, 1], span, {'L': np.tile(A([.6, .2, -.8]), (n, 1)), 'R': un(np.tile(A([-.75, .15, -.65]), (n, 1)))}, first={'L': 0., 'R': al}, last={'L': 0., 'R': al}); wn, h = G_['R'][0], G_['R'][1]; pole = un(un(pole) * (1 - up_)[:, None] + A([-.75, .15, -.65]) * up_[:, None]); b.arm(k, wn, h, pole)
        if not hold[k].all():
            if c == 'Walking' and k == 'R': d_ = wn - sh; fw_ = S(.02, .32, -d_[:, 1]); wn = wn + (fw_ * (1 - u))[:, None] * A([0, .035, -.085])      # the arm swings loosely: the forearm no longer comes up level in front
            if c == 'Hit' and k == 'R': wn = wn + (1 - u)[:, None] * A([-.016, -.050, 0]) + np.exp(-((np.arange(n) - 21.8) / 1.0) ** 2)[:, None] * A([-.030, -.022, 0])      # on its way back to the wood the free hand stays off the belly
            b.arm(k, wn, h, pole); h, bend = natural(b, k, h, u, LIM[c]); print('   ', c, k, 'free wrist was bent', bend[u < .5].max().round(0), 'now', LIM[c])
        b.arm(k, wn, h, pole); L = openhand(free); F_ = {m: slerp(np.tile(np.eye(3), (n, 1, 1)), np.tile(q, (n, 1, 1)), 1 - u) for m, q in L.items()}; b.fingers(k, F_)
        if k == 'R': b.set('B_R_FingerBase', h)
    if c == 'Death': fall(b, c)
    b.settle = c != 'Death'
    if c != 'Dead': b.tail(loop=c in ('Standing', 'Walking', 'Jog'))
    return b, hold
if __name__ == '__main__':
    out = {}; tot = {}
    for c in sorted({k.split('|')[0] for k in g.files}):
        b, hold = convert(c, .20 if c in ('Walking', 'Jog') else .42); out |= {c + '|R': b.r, c + '|p': b.p, c + '|s': g[c + '|s'] if c + '|s' in g.files else np.ones((b.n, len(N), 3))}; print(c, b.n, {k: f'{int(v.sum())}/{len(v)}' for k, v in hold.items()})
    np.savez(P / 'work/claude/clips1.npz', **out)
