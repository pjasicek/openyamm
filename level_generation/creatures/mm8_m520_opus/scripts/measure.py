from geo import *
m = Mesh.load(P / 'work/skin.npz'); v, f, _ = m.p['Skin']; t = tri(f); T = Tree(v, t); r = np.load(P / 'work/cage_rig.npz'); J = dict(zip(map(str, r['bn']), r['J']))
def ring(c, d, up, n=8, lim=.4):
    d = un(d); a = un(np.array(up, float) - d * (np.array(up, float) @ d)); b = np.cross(d, a); A = np.linspace(0, 2 * math.pi, n, endpoint=False); q = np.cos(A)[:, None] * a + np.sin(A)[:, None] * b; return np.round(T.ray(np.repeat([c], n, 0), q, lim)[0] * 1000)
for n, a, b in (('arm', 'upperarm01.L', 'lowerarm01.L'), ('fore', 'lowerarm01.L', 'wrist.L'), ('thigh', 'upperleg01.L', 'lowerleg01.L'), ('calf', 'lowerleg01.L', 'foot.L')):
    for x in (.1, .3, .5, .7, .9): c = J[a] * (1 - x) + J[b] * x; print(n, x, c.round(3), ring(c, J[b] - J[a], (0, -1, 0)))
for z in (1.40, 1.33, 1.25, 1.15, 1.05, 1.00, .95, .90): c = np.array([1e-3, -.02, z]); print('trunk', z, ring(c, (0, 0, -1), (0, -1, 0)))
for z in (1.70, 1.65, 1.60, 1.55, 1.52, 1.50): c = np.array([1e-3, -.08, z]); print('head', z, ring(c, (0, 0, -1), (0, -1, 0), 12))
ft = v[(v[:, 0] > 0) & (v[:, 2] < .1)]; print('foot', ft.min(0).round(3), ft.max(0).round(3)); print({k: J[k].round(3).tolist() for k in ('foot.L', 'toe1-1.L', 'toe1-2.L', 'toe5-1.L', 'toe3-1.L')}); print('crown', v[:, 2].max())
