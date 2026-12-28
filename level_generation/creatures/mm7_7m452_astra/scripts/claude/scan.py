"""scan.py: tries numbers of the blow and prints bend of both wrists, elbow and tip"""
from attack import *
import io, contextlib
from kit import Rig
b = Rig(P / 'work/claude/bill.npz'); tv = b.v[b.v[:, 0].argmax()]; r0, p0 = [x[0] for x in load_clips(P / 'work/claude/clips1.npz')['Standing']]
def ev(name, over, key='ax1'):
    with contextlib.redirect_stdout(io.StringIO()): s, t = build(key, (r0, p0), skel.rest(), over=over)
    o = []
    for k in 'LR': f = un(s.p[:, IX[f'B_{k}_Hand']] - s.p[:, IX[f'B_{k}_Forearm']]); o.append(np.degrees(np.arccos((f * s.r[:, IX[f'B_{k}_Hand']][:, :, 1]).sum(1).clip(-1, 1))))
    tip = s.p[:, IX['Sword']] + s.r[:, IX['Sword']] @ tv; print(f'{name:26s} L', o[0][[9, 11, 13, 15, 17, 19, 21, 22, 23, 24, 26, 30]].round().astype(int), 'max', int(o[0].max()), '| R', o[1][[9, 11, 13, 15, 17, 19, 21, 22, 23, 24, 26, 30]].round().astype(int), int(o[1].max()), '| tip lowest behind', tip[10:20, 2].min().round(2), 'back', tip[10:20, 1].max().round(2), 'at hit', tip[24].round(2)); q = []
    for k, sg in (('L', -1), ('R', 1)): h = s.p[:, IX[f'B_{k}_Hand']] + s.r[:, IX[f'B_{k}_Hand']] @ np.array([0, GRIP, PAD * sg]) - s.p[:, IX['Sword']]; a = s.r[:, IX['Sword']][:, :, 0]; q.append(int(1e3 * np.linalg.norm(h - a * (h * a).sum(1)[:, None], axis=1).max()))
    w = []
    for k in 'LR': f = s.r[:, IX[f'B_{k}_Forearm']]; z = np.swapaxes(f, 1, 2) @ s.r[:, IX[f'B_{k}_Hand']]; j = np.degrees(Ro.from_matrix(np.swapaxes(z[:-1], 1, 2) @ z[1:]).magnitude()); w += [int(j.max()), int(j.argmax())]
    hd = s.p[:, IX['B_Head']] + s.r[:, IX['B_Head']] @ np.array([0, -.01, .10]); cl = {k: np.linalg.norm(s.p[:, IX[f'B_{k}_Hand']] + s.r[:, IX[f'B_{k}_Hand']] @ np.array([0, .08, 0]) - hd, axis=1)[4:24] for k in 'LR'}; ps = np.degrees(Ro.from_matrix(np.swapaxes(s.r[:-1, IX['B_Pelvis']], 1, 2) @ s.r[1:, IX['B_Pelvis']]).magnitude()) * 30; ua = [np.degrees(Ro.from_matrix(np.swapaxes(s.r[:-1, IX[f'B_{k}_UpperArm']], 1, 2) @ s.r[1:, IX[f'B_{k}_UpperArm']]).magnitude()) for k in 'LR']
    print('    hand to middle of head', {k: (v.min().round(3), int(v.argmin()) + 4) for k, v in cl.items()}, 'pelvis', int(ps.max()), int(ps.argmax()), 'upper arms per frame', [(int(x.max()), int(x.argmax())) for x in ua])
    print('    tip in the wind-up', (np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30 / 1.736)[:23].max(axis=0).round(1)); print('    off the wood (mm) L, R', q, 'wrist jump, frame L R', w, 'tip speed 24..34', (np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30 / 1.736)[23:34].round(1)); return s
if __name__ == '__main__':
    E_ = [[.8, .81], [.95, 1.], [1.15, 1.2], [1.6, 1.7]]; sh_ = lambda y, z: [[0, 0, 0, 0], [.15, 0, 0, 0], [.35, 0, -.14, .03], [.58, 0, y, z], [.70, 0, -.14, 0], [.95, .03, -.16, -.08], [1.12, .03, -.14, -.06], [1.36, 0, 0, 0], [1.6, 0, 0, 0]]
    T2 = [[0, 0], [.12, .15], [.26, .26], [.52, .42], [.65, .60]] + E_
    for n, o in (('now', {}), ('T2', dict(time=T2)), ('T2 soft1', dict(time=T2, bodysoft=1.)), ('T2 soft1.4', dict(time=T2, bodysoft=1.4)), ('T2 soft1 up', dict(time=T2, bodysoft=1., shift=sh_(-.14, .09))), ('T2 soft1 fwd', dict(time=T2, bodysoft=1., shift=sh_(-.22, .05))), ('soft1 fwd up', dict(time=T2, bodysoft=1., shift=sh_(-.20, .10)))): ev(n, o)
