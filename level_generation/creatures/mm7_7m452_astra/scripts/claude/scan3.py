"""scan3.py '<json list of [name, overrides]>': the face against both arms in the wind-up (mm, frames 3-24), the billhook against the body, the hands' distance to the wood"""
import sys, json; spec = json.loads(sys.argv[1]); sys.argv = ['x', str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'work/claude/clips.npz')]
from clash import *
from attack import build, load_clips
import io, contextlib
from scipy.spatial.transform import Rotation as Ro
r0, p0 = [x[0] for x in load_clips(P / 'work/claude/clips1.npz')['Standing']]; hw = b.w[:, [IX['B_Head']]].sum(1); hd = np.flatnonzero((hw > .85)); aw = sum(arm.values()) + sum(up.values()); fl = np.isin(b.tag, ['FleeceL', 'FleeceR']); FA2 = b.f[(aw[b.f].min(1) > .45) | fl]
def trunk(s): d = s.p[:, IX['B_L_Forearm'], 2] - s.p[:, IX['B_L_UpperArm'], 2]; q = s.r[:, IX['B_L_UpperArm']]; v = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', q[:-1], q[1:])).magnitude()); return f'elbow over shoulder cm {(d[30:42] * 100).round().astype(int).tolist()} turn {v[30:42].round().astype(int).tolist()}'
for name, ov in spec:
    with contextlib.redirect_stdout(io.StringIO()): s, t = build('ax1', (r0, p0), skel.rest(), over=ov)
    o = []
    for i in range(3, 44):
        v = b.skin(s.r[i], s.p[i]); w = bv @ s.r[i, IX['Sword']].T + s.p[i, IX['Sword']]; T0 = Tree(v, b.f); a_, _ = deep(T0, no_hand & ~soft, w); T2 = Tree(v, FA2); d, k, c, _, n = T2.near(v[hd], .07); q = ((v[hd] - c) * n).sum(1); q = np.where((d < .068) & (np.abs(q) > .7 * d), -q, 0); o.append((max(0, q.max()) * 1e3, a_))
    o = A(o); print(f'{name:16s} head', o[:, 0].round(0).astype(int).tolist(), 'bill', {i + 3: int(q) for i, q in enumerate(o[:, 1]) if q > 2}, trunk(s), 'shoulder step cm', (nrm(np.diff(s.p[:, IX['B_L_UpperArm']], axis=0)).ravel()[[0, 1, -2, -1]] * 100).round(1).tolist(), flush=True)
