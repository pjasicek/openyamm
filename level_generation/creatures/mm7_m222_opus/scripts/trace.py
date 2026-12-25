"""The attack against the victim, who stands straight ahead: python trace.py [clip] -> a table for every frame (angle between blade and straight ahead, its sideways part, tip in front of the hips, tip
speed, its part towards the victim, height) and review/a_blow.png: the hit and two frames on both sides as the player sees them (eyes 1.67 m high, 1.9 m in front of her), and as a side view.
x = her left, y = towards the victim, z = up, metres."""
from film import *
from motion import IX
BLOW = .77; EYE = np.array([0, -1.9, 1.67])
def seen(v, eye=EYE, at=(0, 0, 1.15)):
    """Perspective of the player's eye put into the points, so that the plain renderer from azimuth 0 shows it."""
    f = np.asarray(at, float) - eye; f /= np.linalg.norm(f); r = np.array([1., 0, 0]); u = np.cross(r, f); q = v - eye; d = np.maximum(q @ f, .15); return np.c_[(q @ r) / d * 1.9, d, (q @ u) / d * 1.9]
def rows(k):
    c = dict(np.load(P / 'work/clips.npz')); t = c[k + '|t']; n = len(t); G, M = zip(*[sword_frame(c, k, i) for i in range(n)]); G, M = np.array(G), np.array(M); tip = G + M @ TIP; d = tip - G; d /= np.linalg.norm(d, axis=1)[:, None]; pv = c[k + '|p'][:, IX['B_Pelvis']]; v = np.r_[[[0, 0, 0]], np.diff(tip, axis=0)] / (t[1] - t[0]); return c, t, G, M, tip, d, pv, v
if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else 'attack'; c, t, G, M, tip, d, pv, v = rows(k); print('fr     t | off  side  up | tip  x      in front of the hips   z | speed  towards  down | hand x      y      z'); b = int(np.abs(t - BLOW).argmin())
    for i in range(len(t)): print(f'{i:2d} {t[i]:5.2f} | {np.degrees(np.arccos(np.clip(-d[i, 1], -1, 1))):4.0f} {np.degrees(np.arctan2(d[i, 0], -d[i, 1])):5.0f} {np.degrees(np.arcsin(d[i, 2])):4.0f} | {tip[i, 0]:6.2f} {pv[i, 1] - tip[i, 1]:12.2f} {tip[i, 2]:16.2f} | {np.linalg.norm(v[i]):5.1f} {-v[i, 1]:7.1f} {-v[i, 2]:7.1f} | {G[i, 0]:6.2f} {G[i, 1]:6.2f} {G[i, 2]:6.2f}' + ('   <- hit' if k == 'attack' and i == b else ''))
    if k == 'attack':
        fr = range(b - 2, b + 3); X = [full(c, k, f) for f in fr]; fast.save([[fast.draw(seen(x[0]), x[1], x[2], 0, 0, (0, 1.9, 0), 2.5, 560, 2) for x in X], [fast.draw(*x, 90, 0, (0, -.45, 1.0), 2.5, 560, 2) for x in X]], P / 'review/a_blow.png')
