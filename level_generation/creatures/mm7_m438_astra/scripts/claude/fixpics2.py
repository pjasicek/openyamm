"""fixpics2.py: before (STOP A of the Claude round, work/stopA) and after of the corrections made before the UV freeze, same clip, frame and camera, into review/claude/fixes/."""
import strip as s_
from strip import *
O_ = P / 'review/claude/fixes'
def use(b, k): s_.B, s_.K = b, k; s_.BV = b['v'] * 1000; s_.KV = k['v'] * 1000; s_.WD2 = np.array([np.bincount(a.astype(int), w, len(NAMES)) for a, w in zip(b['j'], b['w'])])
A = P / 'work/stopA'; ST = dict(before=(np.load(A / 'body.npz'), np.load(A / 'club.npz'), G('', A / 'mm7_m438.glb')), after=(np.load(W / 'body.npz'), np.load(W / 'club.npz'), G('', P / 'export/mm7_m438.glb')))
at = lambda M, n, d=(0, 0, 0): (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000 + d, 1])[:3]
V_ = dict(F15=('Standing', 0, [(-90, 0, None, (0, 0, 1180), 760), (-90, 0, None, (0, 0, 820), 760)]), F16=('Standing', 0, [(20, 0, 'L_Hand', (0, 0, 60), 420), (90, 0, 'L_Hand', (0, 0, 60), 420)]), F17=('Standing', 0, [(-90, 0, 'L_Hand', (0, -160, 0), 620), (-45, 0, None, (0, 0, 880), 1860)]),
          F18=('Standing', 0, [(150, 0, 'R_Calf', (0, 0, -210), 600), (0, 0, 'R_Calf', (0, 0, -210), 600)]), F19=('Standing', 0, [(-35, 10, 'R_Forearm', (-40, 0, -90), 280), (0, 0, 'L_Hand', (0, -40, -40), 300)]), F20=('Attack', 20, [(-90, 0, 'Pelvis', (0, 0, 80), 460), (180, 15, 'Pelvis', (0, 0, 80), 460)]),
          F21=('Standing', 0, [(0, 0, 'L_Foot', (0, 0, 60), 330), (-20, 25, 'L_Foot', (0, 0, 60), 330)]), F22=('Standing', 0, [(180, 0, 'L_Calf', (-60, 0, 0), 560), (150, 0, 'L_Calf', (-60, 0, 0), 560)]))
for lab, (b, k, g) in ST.items():
    use(b, k)
    for n, (c, f, vs) in V_.items(): t, M, Sw = mats(g, c); ms = s_.posed(M[f], Sw[f]); show(ms, [(az, el, np.array(d, float) if j is None else at(M[f], j, d), sp_) for az, el, j, d, sp_ in vs], O_ / f'{n}_{lab}.jpg', size=520, w=520, cols=2)
from PIL import Image as I; ns = list(V_); im = I.new('RGB', (2080, 520 * len(ns)))
for r, n in enumerate(ns): [im.paste(I.open(O_ / f'{n}_{l}.jpg').resize((1040, 520)), (x * 1040, r * 520)) for x, l in enumerate(ST)]
im.save(P / 'work/film/fix2.jpg', quality=88)
