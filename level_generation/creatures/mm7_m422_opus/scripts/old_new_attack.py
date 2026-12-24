"""review/stop_a/attack_old_new.png: the sprite's attack | the installed clip | the new clip at matching moments, same scale; prints step, hip drop and hand path of both."""
import sys; from pathlib import Path; import numpy as np; import fast; from pose import Fig; from glbfig import GlbFig; from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; O = GlbFig(R / 'assets_source/worlds/mm7/models/mm7_m422.glb'); G = Fig(); D = P / 'review/stop_a'; D.mkdir(exist_ok=True); TO = O.length('Attack')
new = [0, .20, .47, .57, .67, .73, .87, 1.13, 1.33]; old = [x * .975 / .72 if x < .72 else .975 + (x - .72) * (TO - .975) / .88 for x in new]; rows = []
for az in (90, 35):
    rows.append([fast.draw(*O.at('Attack', t)[:3], az, 5, (0, -.15, .95), 2.35, 380) for t in old]); rows.append([fast.draw(*G.at('Attack', round(t * 30))[:3], az, 5, (0, -.15, .95), 2.35, 380) for t in new])
fast.save(rows, str(D / 'attack_old_new.png'))
q = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]); n = round(TO * 30) + 1; J = np.array([O.joints('Attack', i / 30)[:, :3, 3] @ q.T for i in range(n)]); names = [O.d['nodes'][j]['name'] for j in O.sk['joints']]
def rep(tag, get, F): 
    p, h, l, r = get('B_Pelvis'), get('B_R_Hand'), get('B_L_Foot'), get('B_R_Foot'); print(tag, f'frames {F}; hips forward {(p[0, 1] - p[:, 1]).max():.2f} m, down {(p[0, 2] - p[:, 2]).max():.2f} m; front foot step {max((l[0, 1] - l[:, 1]).max(), (r[0, 1] - r[:, 1]).max()):.2f} m, lifted {max((l[:, 2] - l[0, 2]).max(), 0):.2f} m; rear ankle up {(r[:, 2] - r[0, 2]).max():.2f} m; claw highest {h[:, 2].max():.2f} m, furthest forward {-h[:, 1].min():.2f} m, lowest after {h[h[:, 2].argmax():, 2].min():.2f} m')
rep('installed', lambda x: J[:, names.index(x)], n); rep('new      ', lambda x: G.joint('Attack', x), G.n('Attack'))
