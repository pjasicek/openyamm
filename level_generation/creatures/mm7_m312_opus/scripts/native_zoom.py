"""Attack, hit and death frames, cropped to the figure and enlarged."""
from pathlib import Path
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m312/native'
def cell(n, S, box):
    a = np.array(Image.open(N / f'{n}.png').convert('RGBA')); m = a[..., 3] > 0; im = Image.fromarray(np.where(m[..., None], a[..., :3], (90, 94, 100)).astype('u1')).crop(box); return im.resize((im.width * S, im.height * S), Image.LANCZOS)
for tag, ns, box in (('attack0', [f'm312a{c}0' for c in 'abcdefgh'], (60, 90, 196, 256)), ('attack2', [f'm312a{c}2' for c in 'abcdefgh'], (60, 90, 196, 256)), ('attack1', [f'm312a{c}1' for c in 'abcdefgh'], (60, 90, 196, 256)), ('death', [f'm312d{c}0' for c in 'abcd'] + ['m312xa0'] , (40, 90, 216, 256)), ('fidget', [f'm312f{c}0' for c in 'abcd'], (60, 90, 196, 256)), ('stand', [f'm312sa{c}' for c in '01234'], (60, 90, 196, 256))):
    c = [cell(n, 4, box) for n in ns]; k = min(4, len(c)); o = Image.new('RGB', (k * c[0].width, (len(c) + k - 1) // k * c[0].height))
    for i, x in enumerate(c): o.paste(x, (i % k * x.width, i // k * x.height))
    o.save(P / f'review/inputs/native_{tag}.png')
