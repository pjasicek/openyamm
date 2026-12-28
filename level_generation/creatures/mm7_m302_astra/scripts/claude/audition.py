"""audition.py <out.jpg> <donor key> ... : library clips on his own body (old mesh, club in hand), first and last frame drawn into his stand; one block per donor: from the victim's eyes and from his right. Keys resolve in work/claude/donors.json (not tracked)."""
from motion import *
from ren import Fig, shot, victim, cam, label, sheet
J = json.loads((W / 'donors.json').read_text()); S0, _ = old('Standing'); S0 = {k: (S0.R[k][0], S0.p[k][0]) for k in S0.R}
def body(d, tq, u=None, edge=True):
    """whole-body transfer: trunk and feet as changes against the donor's first frame, on top of our stand; arms absolute, eased into the stand at both ends"""
    n = len(tq); c = Clip(n); w = np.linspace(0, 1, n); m = ss(0, .12, w) * (1 - ss(.86, 1, w)) if edge else np.ones(n); rel = lambda k: (d.q(k, tq) @ T_(d.q(k, np.zeros(1)))) @ S0[k][0] if k in d.R else None; z = np.zeros(1)
    hip = S0['B_Pelvis'][1] + d.K * (d.pos('B_Pelvis', tq) - d.pos('B_Pelvis', z)); ch = rel('B_Spine2'); hd = rel('B_Head'); nk = rel('B_Neck'); nk = mixR(ch, hd, .5) if nk is None else nk; c.trunk(hip, rel('B_Pelvis'), rel('B_Spine'), ch, nk, hd)
    for S in 'RL':
        b = f'B_{S}_'; f = S0[b + 'Foot'][1] + d.K * (d.pos(b + 'Foot', tq) - d.pos(b + 'Foot', z)); Rf = rel(b + 'Foot'); kd = d.pos(b + 'Calf', tq) - .5 * (d.pos(b + 'Thigh', tq) + d.pos(b + 'Foot', tq)); leg(c, S, f, Rf, unit(kd) + .3 * Rf[:, :, 2])
        a = {k: mixR(np.tile(S0[b + k][0], (n, 1, 1)), d.q(b + k, tq), m) for k in ('UpperArm', 'Forearm', 'Hand')}; cl = d.q(b + 'Clavicle', tq) @ T_(d.q(b + 'Clavicle', z)) if b + 'Clavicle' in d.R else None; arm(c, S, a['UpperArm'], a['Forearm'], a['Hand'], clav=mixR(c.R['B_Spine2'], cl, .6) if cl is not None else None)
    low = np.minimum(c.p['B_R_Foot'][:, 1], c.p['B_L_Foot'][:, 1]) - 76
    for k in c.p: c.p[k] = c.p[k] - np.outer(np.minimum(low, 0), Y)
    return c
def ride(c, fig):                                           # cap and beard joints of the old mesh ride rigidly, only to have a picture
    for k in RIG.names:
        if k not in c.R: c.put(k, c.R[RIG.par[k]] if k.startswith('Cap') else S0[k][0] if k not in ('Lock',) and not k.startswith('Lock') else c.R['B_Spine2'])
def matrices(c, i): return {k: np.block([[c.R[k][i], c.p[k][i][:, None] * .001], [np.zeros((1, 3)), np.ones((1, 1))]]) for k in c.R}
if __name__ == '__main__':
    out, ks = sys.argv[1], sys.argv[2:]; o = dict(k.split('=') for k in ks if '=' in k); ks = [k for k in ks if '=' not in k]; fig = Fig(); rows = []; per = int(o.get('per', 10))
    for k in ks:
        d = Donor(*J[k]); n = round(d.dur * 30) + 1; tq = np.arange(n) / 30; c = body(d, np.minimum(tq, d.dur)); finish(c, 1.); ride(c, fig); f0, f1 = [float(x) for x in o.get('span', '0:1').split(':')]; ids = np.linspace(f0 * (n - 1), f1 * (n - 1), per).round().astype(int); tip = np.array([c.p['Sword'][i] + c.R['Sword'][i] @ (fig.cv[np.linalg.norm(fig.cv, axis=1).argmax()] * 1000) for i in range(n)]); sp = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1)] * .03
        print(k, 'dur', round(d.dur, 2), 'K', round(d.K, 2), 'tip speed', sp.round(1).tolist()); PX = [fig.pose(matrices(c, i)) for i in ids]; H = float(o.get('H', 2.2))
        for v, cm in (('eye', victim(H=H * 1.15, target=(0, .8, .1))), ('right', cam(-90, 4, (0, .85, .1), H))): rows.append([label(shot(*q, fig.F, fig.col, cm, (300, 320)), f'{k} {v} k{i} {i / 30:.2f}') for i, q in zip(ids, PX)])
    sheet(rows, out)
