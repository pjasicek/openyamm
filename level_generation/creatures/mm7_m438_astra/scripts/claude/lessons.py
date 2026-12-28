"""lessons.py: the seven points of BATCH7_NOTES.md ("Lessons of the first final review") on the painted candidate. Numbers on the screen, boards into work/film/: les_side, les_front (attack, textured), les_hit, les_open (openings at hem, waist, sleeve ends, headband in bent poses)."""
import tx_look as T
from tx_look import *
g = G('', GL / 'mm7_m438.glb'); ix = NAMES.index; bp = lambda n: np.r_[BIND['p'][ix(n)] * 1000, 1]
def P_(M, n, d=(0, 0, 0)): return (M[ix(n)] @ (bp(n) + np.r_[d, 0]))[:3]
t, M, Sw = mats(g, 'Attack'); club = np.load(W / 'club.npz')['v'] * 1000; axis = None
face0 = np.array([0, -1., 0]); print('Attack: frame, face off to the side (deg), club tip and hand (mm; x to his left, y back, z up), trunk centre x')
end = club[np.argsort(np.linalg.norm(club - BIND['p'][ix('L_Hand')] * 1000, axis=1))[-40:]].mean(0)
for k in range(8, 34, 1):
    f = M[k][ix('Head')][:3, :3] @ face0; tip = (Sw[k] @ np.r_[end, 1])[:3]; h = P_(M[k], 'L_Hand'); c = P_(M[k], 'Spine2' if 'Spine2' in NAMES else 'Neck'); d = tip - h
    print(k, 'face %.0f' % np.degrees(np.arctan2(f[0], -f[1])), 'nod %.0f' % np.degrees(np.arctan2(-f[2], np.hypot(f[0], f[1]))), 'tip', tip.round().astype(int), 'hand', h.round().astype(int), 'club pitch %.0f yaw %.0f' % (np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1]))), np.degrees(np.arctan2(d[0], -d[1]))), 'chest', c.round().astype(int))
w = B['w']; j = B['j'].astype(int); mv = BV; f = B['f'].astype(int); a = np.linalg.norm(np.cross(mv[f[:, 1]] - mv[f[:, 0]], mv[f[:, 2]] - mv[f[:, 0]]), axis=1); va = np.bincount(f.ravel(), np.repeat(a, 3), len(mv))
MASS = {'Pelvis': 14, 'Spine': 14, 'Chest': 16, 'Head': 8, 'UpperArm': 3, 'Forearm': 2, 'Thigh': 10, 'Calf': 4.5, 'Foot': 1.5}
print('names', NAMES)
t, M, Sw = mats(g, 'Hit')
for k in range(0, len(t), 2):
    s = 0; m = 0
    for n in NAMES:
        q = next((v for a_, v in MASS.items() if n.endswith(a_) or n == a_ or (a_ == 'Spine' and n.startswith('Spine'))), 0); s = s + q * P_(M[k], n); m += q
    c = s / m; fy = [P_(M[k], n)[1] for n in ('L_Foot', 'R_Foot')]; print('Hit', k, 'centre y %.0f' % c[1], 'feet y (ankles)', [round(y) for y in fy], 'toes about', [round(y - 160) for y in fy], 'heels about', [round(y + 60) for y in fy], 'head y %.0f z %.0f' % tuple(P_(M[k], 'Head')[1:]))
def strip(name, clip, frames, cams, size=430):
    im = Image.new('RGB', (size * len(frames), size * len(cams)))
    for x, k in enumerate(frames):
        Md = Model(clip, k, 'a')
        for y, (az, el, c, sp) in enumerate(cams): im.paste(Md.shot(az, el, np.array(c, float), sp, size), (x * size, y * size))
    im.save(W / f'film/{name}.jpg', quality=90)
strip('les_side', 'Attack', [6, 10, 14, 16, 18, 20, 23, 27], [(90, 0, (0, -200, 1000), 2300), (0, 0, (0, 0, 1000), 2300)])
strip('les_hit', 'Hit', [0, 4, 6, 9, 12, 15, 17, 20], [(-90, 0, (0, 100, 900), 2000), (0, 0, (0, 0, 900), 2000)])
Os = [('Attack', 20, 'Pelvis', (0, 60, 110), -160, -25, 420), ('Hit', 9, 'Pelvis', (0, -60, 110), 0, -25, 420), ('Walk2', 30, 'Pelvis', (0, 60, 110), 180, -30, 420), ('Walk2', 18, 'L_Foot', (0, 0, 70), 20, 25, 330), ('Jog', 8, 'L_Foot', (0, 0, 70), 160, 25, 330), ('Death', 38, 'L_Foot', (0, 0, 60), 0, 10, 330), ('Standing', 0, 'Head', (0, 0, 130), 20, -45, 300), ('Death', 30, 'R_Calf', (0, 0, 30), -20, 35, 330)]
im = Image.new('RGB', (2400, 1200))
for i, (cl, k, n, d, az, el, sp) in enumerate(Os):
    _, M, _ = mats(g, cl); k = min(k, len(M) - 1); im.paste(Model(cl, k, 'a').shot(az, el, P_(M[k], n, d), sp, 600), (i % 4 * 600, i // 4 * 600))
im.save(W / 'film/les_open.jpg', quality=90)
