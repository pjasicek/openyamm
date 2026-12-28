"""fixpics.py: before (Astra's mesh) and after (this round) of every fault, same pose and camera, into review/claude/fixes/."""
import strip as s_
from strip import *
def use(b, k):
    s_.B, s_.K = b, k; s_.BV = b['v'] * 1000; s_.KV = k['v'] * 1000; s_.WD2 = np.array([np.bincount(a.astype(int), w, len(NAMES)) for a, w in zip(b['j'], b['w'])])
O_ = P / 'review/claude/fixes'; O_.mkdir(exist_ok=True); t, M, Sw = mats(G('', P / 'export/mm7_m438.glb'), 'Standing'); M, Sw = M[0], Sw[0]; J = lambda n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
head = J('Head') + [0, -20, 80]; sh = (J('R_Calf') + J('R_Foot')) / 2; st = J('R_Forearm') + [0, -10, -60]; hip = J('Pelvis') + [0, 0, -60]; hand = J('L_Hand') + [0, -40, -40]; legs = [0, 0, 480]
V_ = dict(F4=[(0, 0, legs, 1050), (180, 0, legs, 1050)], F8=[(0, 0, sh, 620), (-90, 0, sh, 620)], F9=[(-35, 10, st, 280), (0, 0, hand, 300)], F11=[(150, 0, head, 330), (0, 0, hip + [0, 0, 60], 420)], F10=[(0, 0, (0, 0, 880), 1860), (-90, 0, (0, 0, 880), 1860)])
for lab, d in (('before', W / 'astra'), ('after', W)):
    b = dict(np.load(d / 'body.npz')); k = dict(np.load(d / 'club.npz')); use(b, k); ms = s_.posed(M, Sw)
    for n, v in V_.items(): show(ms, v, O_ / f'{n}_{lab}.jpg', size=600, w=600, cols=2)
print(sorted(x.name for x in O_.iterdir()))
