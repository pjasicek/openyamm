"""fixpics3.py: paint faults of the fix log, before and after, textured render (tx_look.py), same clip, frame and camera, into review/claude/fixes/.
Before = Astra's STOP B3 (work/before_claude) or, for faults of this round, the state made again with BEFORE=1 (work/film/before_glb)."""
import tx_look as T
from tx_look import *
O_ = P / 'review/claude/fixes'; AST = W / 'before_claude'; OWN = W / 'film/before_glb'
V_ = dict(F23=(AST, 0, 0, 'a', [(20, 0, 'L_Calf', (0, 0, 60), 620), (0, 0, 'Pelvis', (0, 0, -100), 620)]), F24=(AST, 0, 0, 'a', [(0, 0, None, (0, 0, 1290), 640), (180, 0, None, (0, 0, 1290), 700)]), F25=(AST, 0, 0, 'a', [(0, 0, None, (0, 0, 1340), 340), (-55, 0, None, (0, 0, 1180), 460)]),
          F26=(AST, 0, 0, 'a', [(0, 0, 'R_Calf', (0, 0, -150), 620), (-70, 0, 'R_Calf', (0, 0, -150), 620)]), F27=(AST, 0, 1, 'a', [(0, 0, None, (0, 0, 1200), 640), (20, 0, 'Head', (0, 0, 60), 330)]),
          F28=(OWN, 0, 0, 'a', [(-60, 0, 'Head', (0, 0, -40), 330), (150, 0, 'Head', (0, 0, -60), 420)]), F29=(OWN, 0, 0, 'b', [(0, 0, 'Pelvis', (0, 0, -140), 460), (60, 0, 'L_Calf', (0, 0, 0), 460)]), F30=(OWN, 0, 0, 'a', [(0, 0, 'Head', (0, 0, 0), 420), (0, 0, None, (0, 0, 1000), 1900)], 'Attack', 22), F31=(OWN, 0, 0, 'a', [(-90, 0, None, (0, 100, 850), 1800), (0, 0, None, (0, 0, 850), 1800)], 'Hit', 10))
g = G('', GL / 'mm7_m438.glb'); at = lambda n, d: (M[fr][NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3] + np.array(d, float); ns = [n for n in V_ if len(sys.argv) < 2 or n in sys.argv[1:]]; sheet = Image.new('RGB', (2080, 520 * len(ns)))
for r, n in enumerate(ns):
    fold, f0, f1, tier, vs = V_[n][:5]; clip, fr = V_[n][5:] or ('Standing', 0); _, M, _ = mats(g, clip)
    for x, (lab, folder, flip) in enumerate([('before', fold, f0), ('after', fold if f1 else GL, f1)]):
        Md = Model(clip, fr, tier, folder, bool(flip)); im = Image.new('RGB', (1300, 650))
        for i, (az, el, j, d, sp) in enumerate(vs): im.paste(Md.shot(az, el, np.array(d, float) if j is None else at(j, d), sp, 650), (i * 650, 0))
        im.save(O_ / f'{n}_{lab}.jpg', quality=90); sheet.paste(im.resize((1040, 520)), (x * 1040, r * 520))
sheet.save(W / 'film/fix3.jpg', quality=88)
