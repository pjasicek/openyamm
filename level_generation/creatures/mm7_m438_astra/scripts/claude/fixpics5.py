"""fixpics5.py: before and after pictures of F56 to F65. Before = STOP C1 (work/before_c1), after = export/. Same pose, camera and plain colours."""
import strip as s_
from strip import *
F_ = P / 'review/claude/fixes'; BF = W / 'before_c1'
def use(body, club):
    b, k = np.load(body), np.load(club); s_.B, s_.K, s_.BV, s_.KV = b, k, b['v'] * 1000, k['v'] * 1000; s_.WD2 = np.array([np.bincount(a.astype(int), w, len(NAMES)) for a, w in zip(b['j'], b['w'])])
jt = lambda M, n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
C1 = {'F56': ('Attack', 28, 'L_UpperArm', (0, 0, -20), 480, [(45, 0), (0, -15), (20, 10)]), 'F57': ('Attack', 12, 'L_Forearm', (0, 0, 0), 280, [(0, -15), (45, 0), (180, 0)]), 'F60': ('Standing', 0, 'Spine1', (-60, 0, 20), 460, [(-40, 0), (-90, 0), (180, 0)]), 'F61': ('Standing', 0, 'R_Calf', (0, 0, -60), 460, [(0, 0), (-90, 0), (180, 0)]),
      'F62': ('Standing', 0, 'Head', (0, -60, 35), 120, [(0, 0), (-30, 0), (30, 0)]), 'F63': ('Standing', 0, 'Neck', (0, 0, 20), 560, [(0, 0), (180, 0), (-90, 0)]), 'F64': ('Hit', 10, 'R_Forearm', (10, 0, 60), 260, [(0, 0), (180, 0), (-90, -40)]), 'F65': ('Dead', 0, 'L_Hand', (0, 0, 0), 420, [(90, -10), (0, -10), (90, -70)])}
SEQ = {'F58': ('Hit', (4, 6, 8, 10, 12, 16), -90, (0, 0, 950), 2200), 'F59': ('Attack', (5, 7, 8, 9, 10, 12), 0, (0, 0, 1080), 2330), 'F56b': ('Attack', (22, 24, 26, 28, 32, 36), 45, (0, -80, 1350), 620)}
for tag, glb, body, club in (('before', BF / 'mm7_m438.glb', BF / 'body.npz', BF / 'club.npz'), ('after', P / 'export/mm7_m438.glb', W / 'body.npz', W / 'club.npz')):
    use(body, club); g = G('', glb); cl = {}
    def pose(c, f): cl.setdefault(c, mats(g, c)); t, M, Sw = cl[c]; j = int(np.abs(t - f / 30).argmin()); return s_.posed(M[j], Sw[j]), M[j]
    for n, (c, f, jn, off, span, views) in C1.items(): ms, M = pose(c, f); show(ms, [(a, e, jt(M, jn) + off, span) for a, e in views], F_ / f'{n}_{tag}.jpg', size=460, cols=3)
    for n, (c, fr, az, ce, span) in SEQ.items():
        im = Image.new('RGB', (330 * len(fr), 360)); d = ImageDraw.Draw(im)
        for i, f in enumerate(fr): im.paste(one(pose(c, f)[0], az, 0, ce, span, 360, 330), (330 * i, 0)); d.text((330 * i + 6, 4), f'{c} f{f}', fill=(255, 220, 120))
        im.save(F_ / f'{n}_{tag}.jpg', quality=88)
