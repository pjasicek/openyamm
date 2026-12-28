"""leadg_sheets.py: enlarged raw native bitmaps of lead G's five characters (gamma 1.4, nearest), into <model>_opus/review/lead_native/. The raw bitmap decides."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lead_sheets as B
C = Path(__file__).resolve().parents[1]; R = C.parents[1]
L = 'abcdefgh'; views = B.views
def std(p, n=4, d=4, f=4, dv='0', fv='0'):
    return {'stand': views(p, 's', 'a', '01234'), 'attack': views(p, 'a', L, '0'), 'attack_q': views(p, 'a', L, '1'), 'attack_side': views(p, 'a', L, '2'),
            'death': views(p, 'd', L[:d], dv) + [p + 'xa0'], 'fidget': views(p, 'f', L[:f], fv), 'hit': views(p, 'n', L[:n], '02'),
            'walk': views(p, 'w', L, '0') + views(p, 'w', L, '2')}
J = {
 'mm7_m398': ('mm7_m398/native', std('m398', 6)),
 'mm6_ske': ('mm6_ske/native', {'stand': views('ske', 'st', 'a', '01234'), 'attack': views('ske', 'at', 'abcdef', '0'), 'death': views('ske', 'dy', 'abcdef', '0'),
             'fidget_hit': views('ske', 'fi', 'abcdef', '0') + views('ske', 'wi', 'abcdef', '0'), 'walk': views('ske', 'wa', 'abcdef', '02')}),
 'mm8_m628': ('mm8_m628/native', std('m628', 6, 5, 4)),
 'mm7_m270': ('mm7_m270/native', std('m270', 6)),
 'mm8_m468': ('mm8_m468_opus/work/native_png', std('m468', 5, 4, 5)),
}
def bmp468():
    """the vampire's 8-bit bitmaps to PNG with a transparent ground (colour index of the corner pixel)"""
    O = C / 'mm8_m468_opus/work/native_png'; O.mkdir(parents=True, exist_ok=True)
    for d in ('sprites_mm8_monsters_20261019', 'sprites_monsters_remaining_20261021'):
        for f in sorted((R / 'assets_legacy' / d / 'assets_dev/engine/sprites').glob('m468*.bmp')):
            im = Image.open(f); a = np.asarray(im); k = a != a[0, 0] if a.ndim == 2 else (a != a[0, 0]).any(2)
            Image.fromarray(np.dstack([np.asarray(im.convert('RGB')), k.astype('u1') * 255]).astype('u1'), 'RGBA').save(O / (f.stem.lower() + '.png'))
if __name__ == '__main__':
    bmp468()
    for m, (d, S) in J.items():
        O = C / f'{m}_opus/review/lead_native'; O.mkdir(parents=True, exist_ok=True); D = C / d
        for n, l in S.items():
            fs = [D / f'{x}.png' for x in l]; print(m, n, sum(f.exists() for f in fs), '/', len(fs))
            B.sheet(fs, 4 if n == 'stand' else 3, 5 if n == 'stand' else (8 if len(l) > 6 else 6), O / f'{n}.png')
        B.sheet([D / f'{x}.png' for x in S['stand']], 10, 3, O / 'head.png', True)
