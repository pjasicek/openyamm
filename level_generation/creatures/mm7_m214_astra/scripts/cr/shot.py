"""Last round, after refit.py: the clips on the skeleton with the new joints. The turn of the head is shared by neck, twist joint and head; the limbs of the bow bend until the string keeps its length;
steps.py adds the drawing hand, the arrow's way and the planted foot. shot.py: work/cr/clips_clear.npz + work/rig.npz -> work/cr/clips.npz, work/stance.npz"""
import sys
from refit import *
from scipy.spatial.transform import Rotation as Ro
from scipy.optimize import brentq
def rv(v): return Ro.from_rotvec(np.asarray(v).reshape(-1, 3)).as_matrix()
class Rig:
    def __init__(s): s.g = dict(np.load(P / 'work/rig.npz', allow_pickle=True)); s.nm = [str(x) for x in s.g['names']]; s.ix = {n: i for i, n in enumerate(s.nm)}; s.par = s.g['parent'].astype(int); s.pos, s.A = s.g['pos'], s.g['R']; s.kids = {i: [j for j in range(len(s.nm)) if s.up(j, i)] for i in range(len(s.nm))}
    def up(s, j, i):
        while j >= 0:
            j = s.par[j]
            if j == i: return True
        return False
    def rigid(s, R, p, j):
        q = s.par[j]; D = R[:, q] @ s.A[q].T; R[:, j] = D @ s.A[j]; p[:, j] = p[:, q] + np.einsum('nij,j->ni', D, s.pos[j] - s.pos[q])
def grow(r, c, k):
    R0, p0 = c[k + '|R'], c[k + '|p']; n, m = len(R0), len(r.nm); R, p = np.zeros((n, m, 3, 3)), np.zeros((n, m, 3)); R[:, :R0.shape[1]], p[:, :p0.shape[1]] = R0, p0
    for j in range(R0.shape[1], m): r.rigid(R, p, j)
    return R, p
def neck_turn(r, R, p):
    """turn of the head about the neck's own axis: one third at each of the three joints. The head itself stays exactly where and as it was"""
    a, t, h = (r.ix[n] for n in ('B_Neck', 'B_NeckTwist', 'B_Head')); ax = r.pos[h] - r.pos[a]; ax = ax / np.linalg.norm(ax); D = lambda j: R[:, j] @ r.A[j].T; rel = D(a).transpose(0, 2, 1) @ D(h); q = Ro.from_matrix(rel).as_quat(); tw = 2 * np.arctan2(q[:, :3] @ ax, q[:, 3]); tw = np.unwrap(tw); tw -= 2 * np.pi * round(tw.mean() / 2 / np.pi); D0 = D(a).copy()
    # bending (what is left of the turn): half of it at the twist joint
    sw = Ro.from_matrix(rel) * Ro.from_rotvec(np.outer(tw, ax)).inv(); R[:, a] = D0 @ rv(np.outer(tw / 3, ax)) @ r.A[a]; R[:, t] = D0 @ Ro.from_rotvec(sw.as_rotvec() * .5).as_matrix() @ rv(np.outer(tw * 2 / 3, ax)) @ r.A[t]; p[:, t] = p[:, a]; return np.degrees(np.abs(tw).max())
def limbs(r, R, p, f, th):
    """bend of the bow at frame f: every joint of a limb turns by th (rad) towards the string"""
    bo = r.ix['Bow']
    for s, S in ((1, 'Top'), (-1, 'Bottom')):
        js = [r.ix[f'Bow{S}Limb{i + 1}'] for i in range(3)] + [r.ix['Bow' + S]]; q = bo; B = R[f, bo]
        for i, j in enumerate(js): p[f, j] = p[f, q] + R[f, q] @ r.A[q].T @ (r.pos[j] - r.pos[q]); q = j; a = -s * th * min(i + 1, 3); R[f, j] = B @ rv([a, 0, 0])[0] @ r.A[bo].T @ r.A[j]
STR = {}
def string(r, R, p, f):
    """length of the string over its three rings, m"""
    if not STR: v, w = r.g['v'], r.g['w']; MT = tags(r.g)[1]; u = np.unique(r.g['f'][MT == 'String']); STR.update({n: v[u[w[u, r.ix[n]] > .5]].mean(0) for n in ('BowTop', 'BowNock', 'BowBottom')})
    q = [p[f, r.ix[n]] + R[f, r.ix[n]] @ r.A[r.ix[n]].T @ (x - r.pos[r.ix[n]]) for n, x in STR.items()]; return np.linalg.norm(q[0] - q[1]) + np.linalg.norm(q[1] - q[2])
def bend(r, R, p):
    k = R.copy(), p.copy(); limbs(r, *k, 0, 0.); r2 = r.pos[None].copy(); L0 = string(r, r.A[None], r2, 0); out = []
    for f in range(len(R)):
        def e(th): limbs(r, R, p, f, th); return string(r, R, p, f) - L0
        th = 0. if e(0.) < 2e-4 else brentq(e, 0, .35, xtol=1e-5); limbs(r, R, p, f, th); out.append((np.degrees(3 * th), 1000 * string(r, R, p, f)))
    return np.array(out), 1000 * L0
if __name__ == '__main__':
    r = Rig(); c = dict(np.load(P / 'work/cr/clips_clear.npz')); o = {k: v for k, v in c.items() if k[-2:] not in ('|R', '|p')}; import steps
    for k in sorted({q.split('|')[0] for q in c if q[0] != '_'}):
        R, p = grow(r, c, k); s = c[k + '|s'].copy(); t = neck_turn(r, R, p); steps.run(r, k, R, p, s); b, L0 = bend(r, R, p); print(f'{k:9s} turn of the head {t:.0f} degrees; tips bent by up to {b[:, 0].max():.1f} degrees; string {b[:, 1].min():.1f} to {b[:, 1].max():.1f} mm, at rest {L0:.1f}'); o |= {k + '|R': R, k + '|p': p, k + '|s': s}
        if k == 'Attack': print('   bend per frame', b[18:38, 0].round(0).astype(int).tolist())
    np.savez(P / 'work/cr/clips.npz', **o); np.savez(P / 'work/stance.npz', **o)
