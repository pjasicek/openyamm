"""The right upper arm bone on the sprite and on the model: thickness across its axis at five places in every view where it stands free, and its length. armbone.py -> table and work/tmp/armbone.png"""
from model_table import *
from native_sheets import load
from PIL import Image
J = T['joints']['sa']; SH = T['shift']['sa']; bone = lambda q: (q[..., 0] > 62) & (q[..., 0].astype(int) - q[..., 2] < 75) & (q[..., 0].astype(int) + q[..., 1] > 130)
im = []
for side, L_ in (('R', 'B_R_'), ('L', 'B_L_')):
    for v in (0, 1, 2, 3, 4):
        a = load(f'm628sa{v}'); m = (a[..., 3] > 0) & bone(a[..., :3]); q = lambda k: np.array([J[k][0] * U[v][0] + J[k][1] * U[v][1] + SH[v], J[k][2]]); s, e = q(side + '_Shoulder'), q(side + '_Elbow'); d = (s - e) / np.linalg.norm(s - e); n = np.array([d[1], -d[0]]); o = []; mo = []
        for u in (.12, .25, .38, .50, .62):
            c0 = s + (e - s) * u; x = np.arange(-6, 6, .1); px = c0 + x[:, None] * n; k = m[np.clip((256 - px[:, 1]).astype(int), 0, 255), np.clip((px[:, 0] + 128).astype(int), 0, 255)]; r = max((''.join('1' if i else '0' for i in k)).split('0'), key=len); o.append(round(len(r) * .1 * PX * 1000))
            try: mo.append(round(seg(f'sa{v}', f'Bone.humerus.{side}', L_ + 'UpperArm', L_ + 'Forearm', u) * PX * 1000))
            except Exception: mo.append(None)
        h = 256 - int(max(s[1], e[1])) - 6; x0 = int(min(s[0], e[0]) + 128) - 9; im.append(Image.fromarray(a[h:h + 48, x0:x0 + 36, :3]).resize((360, 480), 0)); print(side, 'view', v, 'sprite mm', o, 'model mm', mo, 'length in the picture px', round(float(np.linalg.norm(s - e)), 1), 'model', round(float(np.linalg.norm(np.subtract(*view(PO['sa'][1][[IX[L_ + 'UpperArm'], IX[L_ + 'Forearm']]], v)))), 1))
w = Image.new('RGB', (1800, 970))
for i, x in enumerate(im): w.paste(x, (i % 5 * 360, i // 5 * 485))
w.save(P / 'work/tmp/armbone.png'); p = PO['sa'][1]; print('model length 3D mm', {s: round(float(np.linalg.norm(p[IX[f'B_{s}_UpperArm']] - p[IX[f'B_{s}_Forearm']]) * PX * 1000)) for s in 'LR'})
