"""Whole figure at one scale (1 px = 8.558 mm): sprite | detailed mesh | game mesh | installed model, five views, rest pose, feet on one line: body_sheet.py <out.png>"""
import sys, subprocess; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m270/native'; out = sys.argv[1]; S = 1.86; R = 660; views = ['0/0', '-45/0', '-90/0', '-135/0', '180/0']; PXM = 1.703 / 199; o = P / 'work/tmp/body'; z = S / 2 - .06
def clay(files, name): f = f'{o}_{name}.png'; subprocess.run([sys.executable, str(P / 'scripts/clay.py'), f, files, 'views=' + ','.join(views), f'at=0,0,{z}', f'size={S}', f'res={R}', 'cull=1'], check=True, stdout=subprocess.DEVNULL); return np.array(Image.open(f).convert('RGB'))[:R]
sp = []; CX = {0: 128.3, 1: 128.3, 2: 127.2, 3: 128.3, 4: 128.0}
for i in range(5):
    a = Image.open(N / f'm270sa{i}.png').convert('RGBA'); m = np.array(a)[..., 3] > 0; bot = np.nonzero(m.any(1))[0][-1] + 1; h = S / PXM; cy = bot - z / PXM; bg = Image.new('RGBA', a.size, (107, 107, 107, 255)); bg.alpha_composite(a); q = np.array(bg.convert('RGB').transform((R, R), Image.EXTENT, (CX[i] - h / 2, cy - h / 2, CX[i] + h / 2, cy + h / 2), 0, fillcolor=(107, 107, 107))); sp.append((255 * (q / 255.) ** (1 / 1.35)).astype('u1'))
rows = [np.concatenate(sp, 1), clay('s_high.npz', 'hi'), clay('s_low.npz', 'lo'), clay('s_old.npz', 'old')]
im = Image.fromarray(np.concatenate(rows)); d = ImageDraw.Draw(im); [d.text((8, 8 + R * k), t, fill=(255, 255, 0)) for k, t in enumerate(('sprite', 'detailed mesh (rest pose)', 'game mesh (rest pose)', 'installed model'))]; im.save(out); print(out)
