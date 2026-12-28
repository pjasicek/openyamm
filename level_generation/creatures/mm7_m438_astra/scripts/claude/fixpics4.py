"""fixpics4.py: before and after pictures of F35 to F53. Before = the version of review pass 1 (work/before_final1), after = export/. Same pose, camera and plain colours."""
import strip as s_
from strip import *
F_ = P / 'review/claude/fixes'; BF = W / 'before_final1'
def use(body, club):
    b, k = np.load(body), np.load(club); s_.B, s_.K, s_.BV, s_.KV = b, k, b['v'] * 1000, k['v'] * 1000; s_.WD2 = np.array([np.bincount(a.astype(int), w, len(NAMES)) for a, w in zip(b['j'], b['w'])])
jt = lambda M, n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
C1 = {'F35': ('Standing', 0, 'Head', (0, -20, 60), 300, [(0, 0), (-50, 0), (-90, 0)]), 'F36': ('Standing', 0, 'Head', (0, -20, 110), 290, [(-50, 0), (-20, -35), (180, 5)]), 'F37': ('Standing', 0, 'R_Calf', (0, 0, -170), 660, [(0, 0), (-90, 0), (180, 0)]), 'F38': ('Standing', 0, 'R_Forearm', (40, 0, 40), 480, [(0, 0), (-90, 0), (180, 0)]),
      'F39': ('Standing', 0, 'Spine1', (0, 0, 40), 620, [(0, 0), (-60, 0), (180, 0)]), 'F40': ('Dead', 0, 'L_Calf', (0, 0, -60), 620, [(90, -10), (0, 0), (150, -30)]), 'F41': ('Standing', 0, 'L_Hand', (0, -130, 0), 560, [(-90, 0), (90, 0), (0, 0)]), 'F42': ('Attack', 13, 'L_UpperArm', (30, 0, 0), 560, [(0, 0), (45, 0), (140, 0)]),
      'F45': ('Standing', 0, 'Pelvis', (0, 0, -20), 1900, [(0, 0), (-90, 0), (180, 0)]), 'F46': ('Dead', 0, 'Pelvis', (0, 150, 100), 2000, [(-90, 0), (-50, -30), (90, -20)]), 'F47': ('Sprint', 8, 'Pelvis', (0, -40, -120), 700, [(-90, 0), (-45, 0), (0, 0)])}
SEQ = {'F43': ('Attack', (12, 14, 15, 16, 17, 18), -90, (0, -150, 1020), 2330), 'F44': ('Attack', (18, 19, 20, 21, 23, 26), 0, (0, 0, 1020), 2330), 'F48': ('Death', (10, 12, 14, 17, 21, 28), -60, (0, 150, 800), 2500), 'F53': ('Attack', (18, 21, 24, 27, 30, 34), -90, (0, -150, 1020), 2330)}
for tag, glb, body, club in (('before', BF / 'export/mm7_m438.glb', BF / 'body.npz', BF / 'club.npz'), ('after', P / 'export/mm7_m438.glb', W / 'body.npz', W / 'club.npz')):
    use(body, club); g = G('', glb); cl = {}
    def pose(c, f): cl.setdefault(c, mats(g, c)); t, M, Sw = cl[c]; j = int(np.abs(t - f / 30).argmin()); return s_.posed(M[j], Sw[j]), M[j]
    for n, (c, f, jn, off, span, views) in C1.items(): ms, M = pose(c, f); show(ms, [(a, e, jt(M, jn) + off, span) for a, e in views], F_ / f'{n}_{tag}.jpg', size=460, cols=3)
    for n, (c, fr, az, ce, span) in SEQ.items():
        im = Image.new('RGB', (330 * len(fr), 360)); d = ImageDraw.Draw(im)
        for i, f in enumerate(fr): im.paste(one(pose(c, f)[0], az, 0, ce, span, 360, 330), (330 * i, 0)); d.text((330 * i + 6, 4), f'{c} f{f}', fill=(255, 220, 120))
        im.save(F_ / f'{n}_{tag}.jpg', quality=88)
