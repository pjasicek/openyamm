"""materials.py: the same square of about 9 cm, viewer at about one metre, of each material: ours above, the nearest material of the accepted mm6_dwa1 below, in colour and grey, with the fine contrast of the grey (sd of luma after taking off
its 6 px blur, over the mean). Needs work/tmp_compare (compare_viewer.sh). -> review/claude/materials.png, materials.txt"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = Path(__file__).resolve().parents[2]; T = P / 'work/tmp_compare'; R = P.parent / 'opus_wave/compare_refs'; H = 90
L = [('skin', 'hand', (270, 330), 'hand', (330, 400)), ('skin, face', 'head', (350, 560), 'head', (420, 385)), ('leather', 'hand', (470, 262), 'hand', (300, 190)), ('steel', 'head', (330, 300), 'head', (330, 215)), ('steel plate', 'hand', (170, 130), 'body', (245, 480)), ('cloth', 'hand', (285, 200), 'hand', (560, 330)), ('wood', 'hand', (560, 385), 'hand', (440, 545)), ('fur / hair', 'hand', (250, 40), 'head', (300, 560)), ('vest leather', 'hand', (450, 150), 'head', (120, 560))]
def cut(d, m, v, c): im = Image.open(d / f'{m}_{v}.png').convert('RGB').crop((600, 96, 1230, 782)); x, y = c; y -= 20; h = H // 2; x = min(max(x, h), im.width - h); y = min(max(y, h), im.height - h); return im.crop((x - h, y - h, x + h, y + h))
S = Image.new('RGB', (len(L) * 190, 4 * 190 + 40), (25, 25, 25)); D = ImageDraw.Draw(S); out = []
for i, (n, v, c, v2, c2) in enumerate(L):
    for j, im in enumerate((cut(T, 'mm8_m440', v, c), cut(R, 'mm6_dwa1', v2, c2))):
        g = np.asarray(im.convert('L'), float); b = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(6)), float); f = (g - b).std() / max(b.mean(), 1); out.append((n, j, g.mean(), f)); big = im.resize((186, 186), Image.LANCZOS); S.paste(big, (i * 190, 20 + j * 400)); S.paste(big.convert('L').convert('RGB'), (i * 190, 20 + j * 400 + 190)); D.text((i * 190 + 3, 4 + j * 400), f'{n} {"ours" if j == 0 else "mm6_dwa1"} {f:.3f}', fill=(255, 230, 120))
S.save(P / 'review/claude/materials.png'); t = 'material          ours: light, fine contrast   mm6_dwa1: light, fine contrast\n' + '\n'.join(f'{n:16s}  {out[2 * i][2]:5.0f}  {out[2 * i][3]:.3f}               {out[2 * i + 1][2]:5.0f}  {out[2 * i + 1][3]:.3f}' for i, (n, *_) in enumerate(L)); (P / 'review/claude/materials.txt').write_text(t + '\n'); print(t)
