"""Limb thickness beside the native frame at equal height, with a ruler: limbs.py <out dir>.
Both are drawn on a common crown and floor line; 1 sprite pixel = K picture pixels; numbers on the ruler are sprite pixels."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image, ImageDraw
from native import sprite
from show import frame, draw
out = Path(sys.argv[1]); K = 9
v, _ = frame('Standing', 0); H = np.ptp(v[:, 1]); mid = (v[:, 1].max() + v[:, 1].min()) / 2
for name, idx, az in (('front', 0, 0), ('side', 2, -90), ('back', 4, 180)):
    s = sprite('sa%d' % idx, 0); h = s.height; W = 190; S = Image.new('RGB', (W * K, h * K), (112, 115, 118)); im = s.resize((s.width * K, h * K), Image.NEAREST); S.paste(im, (20 * K, 0), im)
    pic = draw(v, az, 0, [0, mid, 100], size=H, res=h * K, ss=1); M = Image.fromarray((np.clip(pic, 0, 1) * 255).astype('u1')); M = M.crop(((M.width - W * K) // 2, 0, (M.width - W * K) // 2 + W * K, h * K)); o = Image.new('RGB', (2 * W * K, h * K)); o.paste(S, (0, 0)); o.paste(M, (W * K, 0)); d = ImageDraw.Draw(o)
    for x in range(0, 2 * W, 10): d.line((x * K, 0, x * K, h * K), fill=(150, 150, 150) if x % 50 else (255, 220, 90)); d.text((x * K + 2, 1), str(x % W), fill=(255, 255, 0))
    for y in range(0, h, 10): d.line((0, y * K, 2 * W * K, y * K), fill=(150, 150, 150) if y % 50 else (255, 220, 90)); d.text((2, y * K + 1), str(y), fill=(255, 255, 0)); d.text((W * K + 2, y * K + 1), str(y), fill=(255, 255, 0))
    o.save(out / f'limbs_{name}.png'); print(name, h, 'px, mm per px', round(H / h, 2), s.width)
