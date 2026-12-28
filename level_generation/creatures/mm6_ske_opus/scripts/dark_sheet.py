"""dark_sheet.py [out.png]: installed / before / now from work/dark/shots, head close up from the front and three-quarter, all tiers -> review/dark/before_after.png; share of dark pixels inside the figure (brightest channel under 16 / under 32)"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; O = P / 'work/dark/shots'; N = dict(old='installed', n='before', b='now'); Z = 2.5; im = lambda v, s: Image.open(O / v / f'mm6_ske_{s}.png').convert('RGB')
def fig(a): bg = np.median(a[:40].reshape(-1, 3), 0); m = a.max(2); return (abs(a - bg).max(2) > 14) | (m < 60), m
for s in ('head_a', 'head_b', 'head_c', 'headq_a', 'headq_b', 'headq_c', 'body_a', 'body_b', 'body_c', 'back_a'):
    r = []
    for v in N: k, m = fig(np.asarray(im(v, s).crop(tuple(int(x * Z) for x in (516, 97, 1314, 765)))).astype(int)); r.append(f'{N[v]} {100 * (m[k] < 16).mean():.1f}/{100 * (m[k] < 32).mean():.1f}')
    print(f'{s:8s} % of the figure <16/<32:', '; '.join(r))
B = dict(old=(820, 280, 1040, 560), n=(805, 290, 1025, 570), b=(805, 290, 1025, 570)); W, H = 440, 560; S = Image.new('RGB', (6 * W + 8, 3 * H + 8)); d = ImageDraw.Draw(S)
for i, t in enumerate('abc'):
    for j, q in enumerate(('head', 'headq')):
        for k, v in enumerate(N): x = (j * 3 + k) * W + j * 8; S.paste(im(v, f'{q}_{t}').crop(tuple(int(x * Z) for x in B[v])).resize((W, H), Image.LANCZOS), (x, i * (H + 4))); d.text((x + 8, i * (H + 4) + 6), f'{N[v]} {t.upper()}', fill=(255, 225, 120), font_size=20)
f = sys.argv[1] if len(sys.argv) > 1 else P / 'review/dark/before_after.png'; S.save(f); print(f, S.size)
