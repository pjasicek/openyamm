"""glook.py <out.jpg>: game mesh only, colour, the close pictures of look.py (fast)."""
import runpy, sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from strip import *
out = sys.argv[1]; clip, fr = (sys.argv[2], int(sys.argv[3])) if len(sys.argv) > 3 else ('Standing', 0); t, M, Sw = mats(G('', P / 'export/mm7_m438.glb'), clip); M, Sw = M[fr], Sw[fr]
J = lambda n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]; head = J('Head') + [0, -20, 80]; hand = J('L_Hand') + [0, -40, -40]; sh = (J('R_Calf') + J('R_Foot')) / 2; st = J('R_Forearm') + [0, -10, -60]; fl = (J('Spine1') + J('Spine2')) / 2 + [-60, 0, -20]; hip = J('Pelvis') + [0, 0, -60]; kn = J('L_Calf'); lf = J('L_Foot') + [0, 0, 60]
close = [(0, 0, (0, 0, 880), 1860), (-90, 0, (0, 0, 880), 1860), (180, 0, (0, 0, 880), 1860), (-45, 0, (0, 0, 880), 1860), (-90, 0, hip, 520), (180, 0, hip, 560), (0, 0, hip, 520), (180, 0, kn, 480), (0, 0, sh, 600), (-90, 0, sh, 600), (150, 0, sh, 600), (-35, 10, st, 280), (-60, 5, hand + [0, -250, 0], 420), (0, 0, hand, 300), (0, 0, lf, 330), (90, 0, lf, 330)]
show(posed(M, Sw), close, out, size=600, w=600, cols=4)
