"""Width of the open front between the two vest halves (with trims) at four heights, every frame of every clip, old mesh and clips against new; and how much Standing moves."""
from view import *
new, old = Model(face=False), Model(P / 'work/bind_c6/rig.npz', face=False); cn, co = np.load(P / 'work/cr/clips.npz'), np.load(P / 'work/bind_c6/stance.npz')
def sel(M):
    ch = [RIG.ix[k] for k in ('B_Spine1', 'B_Spine', 'B_Neck')]; vest = np.zeros(len(M.v), bool); vest[np.unique(M.f[np.isin(M.m, ['Vest', 'Edge'])])] = True; vest &= (M.v[:, 1] < -.03) & (np.abs(M.v[:, 0]) < .12) & (M.v[:, 2] > 1.10) & (M.v[:, 2] < 1.45); r = []
    for z in (1.16, 1.22, 1.28, 1.34):
        b = vest & (np.abs(M.v[:, 2] - z) < .022); L, R = np.flatnonzero(b & (M.v[:, 0] > 0)), np.flatnonzero(b & (M.v[:, 0] < 0)); r.append((L[np.argsort(M.v[L, 0])[:4]], R[np.argsort(-M.v[R, 0])[:4]]))
    return r
for nm, M, c in (('old', old, co), ('new', new, cn)):
    s = sel(M); print(nm, 'bind gap mm at z 1.16 1.22 1.28 1.34', [round(1000 * np.linalg.norm(M.v[l].mean(0) - M.v[r].mean(0))) for l, r in s])
    for clip in ('Standing', 'Walking', 'Running', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead'):
        g = []
        for f in range(len(c[clip + '|R'])): v, _ = M.pose(c[clip + '|R'][f], c[clip + '|p'][f]); g.append([1000 * np.linalg.norm(v[l].mean(0) - v[r].mean(0)) for l, r in s])
        print('  ', clip, 'widest', np.max(g, 0).round())
    q = c['Standing|p']; print('   Standing range mm', {k: (1000 * np.ptp(q[:, RIG.ix[k]], 0)).round(1).tolist() for k in ('B_Pelvis', 'B_Spine1', 'B_Head', 'B_L_Hand', 'B_R_Hand', 'B_L_Clavicle')})
