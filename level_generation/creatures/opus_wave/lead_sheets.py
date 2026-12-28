"""lead_sheets.py: enlarged raw native bitmaps of lead E's five characters (gamma 1.4, nearest), into <model>_astra/review/lead_native/. The raw bitmap decides."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[1]
L = 'abcdefgh'
def views(p, a, fr, vs): return [f'{p}{a}{f}{v}' for f in fr for v in vs]
J = {
 'mm6_natf': ('mm6_natf/native', {'stand': views('natf', 'st', 'a', '01234'), 'attack': views('natf', 'at', 'abcdef', '0'), 'death': views('natf', 'de', 'abcdef', '0'),
              'fidget_hit': views('natf', 'fi', 'abcdef', '0') + views('natf', 'wi', 'abcdef', '0'), 'walk': views('natf', 'wa', 'abcdef', '02')}),
 'mm8_m632': ('mm8_m632_claude/references_native', {'stand': views('m632', 's', 'a', '01234'), 'attack': views('m632', 'a', L, '0'), 'attack_side': views('m632', 'a', L, '2'), 'attack_q': views('m632', 'a', L, '1'),
              'death': views('m632', 'd', 'abcd', '02') + ['m632xa0', 'm632xa2'], 'fidget': views('m632', 'f', 'abcde', '01'), 'hit': views('m632', 'n', 'abcde', '02'), 'walk': views('m632', 'w', L, '0') + views('m632', 'w', L, '2')}),
 'mm7_m214': ('mm7_m214/native', {'stand': views('m214', 's', 'a', '01234'), 'attack': views('m214', 'a', L, '0'), 'attack_side': views('m214', 'a', L, '2'), 'attack_q': views('m214', 'a', L, '1'),
              'death': views('m214', 'd', 'abcd', '0') + ['m214xa0'], 'fidget': views('m214', 'f', 'abcde', '0'), 'hit': views('m214', 'n', 'abcde', '02'), 'walk': views('m214', 'w', L, '0') + views('m214', 'w', L, '2')}),
 'mm7_7m452': ('mm7_7m452/native', {'stand': views('7m452', 's', 'a', '01234'), 'death': views('7m452', 'd', 'abcde', '0') + ['7m452xa0', 'm452xa0'], 'fidget': views('7m452', 'f', 'abcd', '0'),
               'hit': views('7m452', 'n', 'abcdef', '02'), 'walk': views('7m452', 'w', L, '0') + views('7m452', 'w', L, '2')}),
 'mm7_m302': ('mm7_m302/native', {'stand': views('m302', 's', 'a', '01234'), 'death': views('m302', 'd', 'abcd', '0') + ['m302xa0'], 'fidget': views('m302', 'f', 'abcd', '0'),
              'hit': views('m302', 'n', 'abcdef', '02'), 'walk': views('m302', 'w', L, '0') + views('m302', 'w', L, '2')}),
}
def cell(f, k, head=False):
    im = Image.open(f).convert('RGBA'); A = np.asarray(im); al = A[..., 3] > 0
    y, x = np.nonzero(al.any(1))[0], np.nonzero(al.any(0))[0]; b = [x[0] - 2, y[0] - 2, x[-1] + 3, y[-1] + 3]
    if head: b[3] = b[1] + int((y[-1] - y[0]) * .30)
    B = np.asarray(im.crop(b)).astype(float); c = 255 * (B[..., :3] / 255) ** (1 / 1.4)
    q = np.where(B[..., 3:] > 0, c, 105.).astype('u1'); q = Image.fromarray(q).resize((q.shape[1] * k, q.shape[0] * k), Image.NEAREST)
    ImageDraw.Draw(q).text((4, 3), Path(f).stem, fill=(255, 255, 0)); return q
def sheet(fs, k, cols, o, head=False):
    q = [cell(f, k, head) for f in fs if f.exists()]; rows = [q[i:i + cols] for i in range(0, len(q), cols)]
    S = Image.new('RGB', (max(sum(i.width + 6 for i in r) for r in rows), sum(max(i.height for i in r) + 6 for r in rows))); y = 0
    for r in rows:
        h = max(i.height for i in r); x = 0
        for i in r: S.paste(i, (x, y + h - i.height)); x += i.width + 6
        y += h + 6
    S.save(o); print(o, S.size)
if __name__ == '__main__':
    for m, (d, S) in J.items():
        O = C / f'{m}_astra/review/lead_native'; D = C / d
        for n, l in S.items(): sheet([D / f'{x}.png' for x in l], 3 if n != 'stand' else 4, 5 if n == 'stand' else (8 if len(l) > 6 else 6), O / f'{n}.png')
        sheet([D / f'{x}.png' for x in S['stand']], 10, 3, O / 'head.png', True)
