"""worst.py <out.jpg>: hole patches and the belt in the frames that strain them most, close, game mesh."""
from strip import *
g = G('', P / 'export/mm7_m438.glb'); rows = []
def cam(M, bone, d=(0, 0, 0)): return (M[NAMES.index(bone)] @ np.r_[BIND['p'][NAMES.index(bone)] * 1000 + d, 1])[:3]
W_ = [('Walk2', 9, 'L_Calf', (30, -60, 60), 30, 0, 420), ('Walk2', 90, 'L_Calf', (40, 0, -160), 60, 0, 420), ('Attack', 10, 'R_Thigh', (-60, 0, -120), -80, 0, 460), ('Attack', 18, 'R_Thigh', (-20, -60, -20), -20, 0, 420), ('Jog', 20, 'L_Calf', (40, 0, 40), 45, 0, 420), ('Dead', 0, 'L_Calf', (40, -40, 60), 20, 40, 480),
      ('Attack', 20, 'Pelvis', (0, 0, 60), 180, 0, 480), ('Attack', 20, 'Pelvis', (0, 0, 60), -90, 0, 480), ('Attack', 20, 'Pelvis', (0, 0, 60), 90, 15, 480), ('Death', 20, 'Pelvis', (0, 0, 60), 180, 20, 480), ('Hit', 9, 'Pelvis', (0, 0, 60), -110, 10, 480), ('Death', 14, 'Pelvis', (0, 0, 60), 0, 0, 480)]
im = Image.new('RGB', (4 * 560, 3 * 560))
for i, (c, f, b, d, az, el, sp_) in enumerate(W_):
    t, M, Sw = mats(g, c); f = min(f, len(M) - 1); x = one(posed(M[f], Sw[f])[:1], az, el, cam(M[f], b, d), sp_, 560); ImageDraw.Draw(x).text((8, 6), f'{c} f{f} {b}', fill=(255, 210, 120)); im.paste(x, (i % 4 * 560, i // 4 * 560))
im.save(sys.argv[1], quality=90)
