"""Thickness and heights of the game mesh (rest pose) against the raw stand bitmaps (195 picture rows = 1.70 m, one row = 8.7 mm): limbtable.py. Limbs: extent across the limb's own axis in a 2 cm slice, seen from the front and from the side."""
from posed import *
CF = sys.argv[1] if len(sys.argv) > 1 else P / 'work/clips.npz'
def cut(pn, a, b, u, h=.012):
    q = V[np.isin(part, [i for i, n in enumerate(PARTS) if n in pn])]; T = FC[np.isin(part[FC[:, 0]], [i for i, n in enumerate(PARTS) if n in pn])]; ax = unit(b - a); c = a + (b - a) * u; pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)): p0, p1 = V[T[:, i]], V[T[:, j]]; d0, d1 = (p0 - c) @ ax, (p1 - c) @ ax; k = d0 * d1 < 0; pts.append(p0[k] + (p1 - p0)[k] * (d0[k] / (d0[k] - d1[k]))[:, None])
    x = np.vstack(pts); f = unit(np.cross(ax, Y)); s = unit(np.cross(ax, X)); return np.ptp(x @ f), np.ptp(x @ s)
J_ = lambda n: Bp[ix[n]]; L = lambda k: J_('B_L_' + k); rows = []
def row(n, sp, m): rows.append((n, sp, m))
f, s = cut(['UpperArm.L', 'ShoulderCap.L'], L('UpperArm'), L('Forearm'), .55); row('upper arm, front', .120, f); row('upper arm, side', .141, s)
f, s = cut(['Forearm.L'], L('Forearm'), L('Hand'), .28); row('forearm, front', .1025, f)
f, s = cut(['Bracer.L'], L('Forearm'), L('Hand'), .72); row('bracer, front', .100, f)
f, s = cut(['Thigh.L'], L('Thigh'), L('Calf'), .45); row('thigh, front', .1675, f); row('thigh, side', .200, s)
f, s = cut(['Knee.L', 'Kneecap.L', 'Thigh.L', 'Shin.L'], L('Thigh'), L('Calf'), .97); row('knee, front', .120, f); row('knee, side', .140, s)
f, s = cut(['Shin.L'], L('Calf'), L('Foot'), .32); row('calf, front', .145, f); row('calf, side', .136, s)
f, s = cut(['Anklet.L'], L('Calf'), L('Foot'), .78); row('anklet, front', .095, f); row('anklet, side', .1125, s)
at = lambda z, pn: np.ptp(np.vstack([(lambda p0, p1, k: p0[k] + (p1 - p0)[k] * ((z - p0[k][:, 2]) / (p1 - p0)[k][:, 2])[:, None])(V[T[:, i]], V[T[:, j]], (V[T[:, i]][:, 2] - z) * (V[T[:, j]][:, 2] - z) < 0) for T in [FC[np.isin(part[FC[:, 0]], [q for q, n in enumerate(PARTS) if n in pn])]] for i, j in ((0, 1), (1, 2), (2, 0))]), axis=0)
row('waist, front', .31, at(1.05, ['Trunk'])[0]); row('waist, side', .28, at(1.05, ['Trunk'])[1]); row('chest, front (69 %)', .436, at(1.173, ['Trunk'])[0]); row('chest, side', .35, at(1.19, ['Trunk', 'Collar'])[1]); row('belt', .375, at(.945, ['Belt'])[0]); row('face', .157, at(1.49, ['Head'])[0]); row('head cloth, bottom', .357, np.ptp(V[isp('HeadCloth')][:, 0])); row('collar', .54, np.ptp(V[isp('Collar')][:, 0])); row('crown rim', .244, np.ptp(V[isp('Crown')][:, 0])); row('foot, long', .315, np.ptp(V[isp('Foot.L')] @ BR[ix['B_L_Foot']][:, 2]))
vs = skin(np.load(CF)['Standing|R'][:1], np.load(CF)['Standing|p'][:1])[0]; k_ = Bp[ix['B_L_Calf']]; q = vs[np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Knee.L', 'Kneecap.L', 'Shin.L', 'Thigh.L')])]; z0 = np.load(CF)['Standing|p'][0, ix['B_L_Calf'], 2]; q = q[np.abs(q[:, 2] - z0) < .03]; rows = [r if r[0] != 'knee, side' else ('knee, side (bent stand)', .140, np.ptp(q[:, 1])) for r in rows]
print('thickness (m)            sprite  model   off'); bad = 0
for n, a, b in rows: d = (b / a - 1) * 100; bad += abs(d) > 10; print(f'{n:24} {a:.3f}  {b:.3f}  {d:+5.1f} %' + ('  OVER 10' if abs(d) > 10 else ''))
S = np.load(CF); R, p = S['Standing|R'][:1], S['Standing|p'][:1]; v = skin(R, p)[0]; H = 1.70; z = lambda j: p[0, ix[j], 2] / H * 100; lo = lambda q: v[isp(q)][:, 2].min() / H * 100
print('\nheights in the stand, % of 1.70 m   sprite   model (his left / right)')
for n, a, l, r in (('crown rim, behind', 100, v[isp('Crown')][:, 2].max() / H * 100, None), ('shoulder joint', 78, z('B_L_UpperArm'), z('B_R_UpperArm')), ('elbow', 64.7, z('B_L_Forearm'), z('B_R_Forearm')), ('wrist', None, z('B_L_Hand'), z('B_R_Hand')), ('fingertips', None, lo('Hand.L'), lo('Hand.R')), ('knee', 28.5, z('B_L_Calf'), z('B_R_Calf')), ('ankle', 7.5, z('B_L_Foot'), z('B_R_Foot')), ('front apron hem', 32.5, lo('ApronFront'), None), ('back panel hem', 35.5, lo('ApronBack'), None)): print(f'{n:32} {a if a is not None else "-":>6}   {l:5.1f}' + (f' / {r:5.1f}' if r is not None else ''))
print('over 10 %:', bad)
