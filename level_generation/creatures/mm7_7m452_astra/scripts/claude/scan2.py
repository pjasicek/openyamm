"""scan2.py: the way of the hands in the recovery against contact with thigh and trunk"""
import sys; sys.argv = ['x', str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'work/claude/clips.npz')]
from clash import *
from attack import build, T, load_clips
import io, contextlib
r0, p0 = [x[0] for x in load_clips(P / 'work/claude/clips1.npz')['Standing']]
def run(name, ov):
    with contextlib.redirect_stdout(io.StringIO()): s, t = build('ax1', (r0, p0), skel.rest(), over=ov)
    o = []
    for i in range(28, 46): v = b.skin(s.r[i], s.p[i]); w = bv @ s.r[i, IX['Sword']].T + s.p[i, IX['Sword']]; a, _ = deep(Tree(v, b.f), no_hand & ~soft, w); d, _ = deep(Tree(v, FT), OKT, v[arm['L'] > .8]); o.append((a, d))
    o = A(o); hp = s.p[28:, IX['B_L_Hand']]; print(f'{name:22s} billhook', o[:, 0].round(0).astype(int).tolist(), 'arm', o[:, 1].round(0).astype(int).tolist(), 'soles', round(min(max(0, 1e3 * b.skin(s.r[i], s.p[i])[:, 2].min()) for i in (41,)), 1), 'hand m/s', (nrm(np.diff(hp, axis=0)).max() * 30).round(1))
pre = [[0, 0, 0, 0], [.12, 0, 0, 0], [.40, -.04, -.14, .14], [.58, 0, -.2, .1], [.7, 0, -.14, 0], [.95, .03, -.16, -.08], [1.06, .1, -.18, .04], [1.16, .2, -.24, .2]]; end = [[1.6, 0, 0, 0]]
for c1, c2 in ((.42, .85), (.4, .6), (.35, .7)):
    for m in ([.14, -.16, .16], [.12, -.24, .2], [.18, -.22, .24]): run(f'{c1} {c2} {m}', dict(crouch=[[0, 1], [.6, .9], [.9, .6], [1.1, .55], [1.2, c1], [1.36, c2], [1.6, 1]], shift=pre + [[1.28] + m, [1.47, 0, 0, 0]] + end))
