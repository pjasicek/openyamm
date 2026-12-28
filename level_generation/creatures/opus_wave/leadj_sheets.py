"""leadj_sheets.py: enlarged raw native bitmaps of lead J's five characters (gamma 1.4, nearest), into <model>_opus/review/lead_native/, and the
single stand frames in tier colours as RGBA (review/lead_native/raw/) for overlays. The raw bitmap decides. Index 0 is the background."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[1]; R = C.parents[1]; A = R / 'assets_legacy'
DIRS = [A / f'{d}/assets_dev/engine/sprites' for d in ('sprites_mm8_monsters_20261019', 'sprites_monsters_remaining_20261021', 'sprites_mm7_monsters_20261021')]
FILES = {f.name.lower(): f for d in DIRS if d.exists() for f in d.iterdir() if f.name.lower()[:4] in ('m286', 'm484', 'm488', 'm576')}
L = 'abcdefgh'
J = {'mm6_min1': ('min1', 'mm6', (771, 772, 773)), 'mm7_m286': ('m286', 'mm7', (287, 288, 289)), 'mm8_m484': ('m484', 'mm8', (485, 486, 487)),
     'mm8_m488': ('m488', 'mm8', (489, 490, 491)), 'mm8_m576': ('m576', 'mm8', (577, 578, 579))}
MIN = C / 'mm6_min1'   # MM6: only PNGs are kept: native/<name>.png and native_variants/<name>_<palette>.png


def palette(world, n):
    d = R / f'assets_dev/worlds/{world}/textures'
    f = next(p for p in d.iterdir() if p.name.lower() == f'pal{n}.act')
    return np.frombuffer(f.read_bytes()[:768], 'u1').reshape(256, 3)


def rgba(name, pal=None):
    if name.startswith('min1'):
        return np.asarray(Image.open(MIN / f'native/{name}.png' if pal is None else MIN / f'native_variants/{name}_{pal}.png').convert('RGBA')).copy()
    im = Image.open(FILES[name + '.bmp']); I = np.asarray(im)
    p = pal if pal is not None else np.array(im.getpalette()[:768], 'u1').reshape(-1, 3)
    return np.dstack([p[I], np.where(I > 0, 255, 0).astype('u1')])


def cell(a, text, k, head=0.):
    al = a[..., 3] > 0; y, x = np.nonzero(al.any(1))[0], np.nonzero(al.any(0))[0]; b = [max(x[0] - 2, 0), max(y[0] - 2, 0), x[-1] + 3, y[-1] + 3]
    if head: b[3] = b[1] + int((y[-1] - y[0]) * head)
    B = a[b[1]:b[3], b[0]:b[2]].astype(float); c = 255 * (B[..., :3] / 255) ** (1 / 1.4)
    q = Image.fromarray(np.where(B[..., 3:] > 0, c, 105.).astype('u1')); q = q.resize((q.width * k, q.height * k), Image.NEAREST)
    ImageDraw.Draw(q).text((4, 3), text, fill=(255, 255, 0)); return q


def sheet(q, cols, o):
    if not q: return
    rows = [q[i:i + cols] for i in range(0, len(q), cols)]
    S = Image.new('RGB', (max(sum(i.width + 6 for i in r) for r in rows), sum(max(i.height for i in r) + 6 for r in rows))); y = 0
    for r in rows:
        h = max(i.height for i in r); x = 0
        for i in r: S.paste(i, (x, y + h - i.height)); x += i.width + 6
        y += h + 6
    S.save(o); print(o, S.size)


def have(n):
    return (MIN / f'native/{n}.png').exists() if n.startswith('min1') else n + '.bmp' in FILES


if __name__ == '__main__':
    for m, (p, w, pals) in J.items():
        six = p == 'min1'; st = 'wka' if six else 'sa'
        O = C / f'{m}_opus/review/lead_native'; (O / 'raw').mkdir(parents=True, exist_ok=True); P = list(pals) if six else [palette(w, n) for n in pals]
        get = lambda act, frames, views: [cell(rgba(n), n, 3) for f in frames for v in views for n in [f'{p}{act}{f}{v}'] if have(n)]
        sheet([cell(rgba(f'{p}{st}{v}'), f'{p}{st}{v}', 4) for v in '01234' if have(f'{p}{st}{v}')], 5, O / 'stand.png')
        sheet([cell(rgba(f'{p}{st}{v}'), f'{p}{st}{v}', 10, .34) for v in '01234' if have(f'{p}{st}{v}')], 3, O / 'head.png')
        sheet([cell(rgba(f'{p}{st}{v}', q), f'{p}{st}{v} pal{n}', 4) for n, q in zip(pals, P) for v in '013'], 3, O / 'tiers.png')
        A = dict(a='at', d='de', f='fi', n='wi', w='wk') if six else dict(zip('adfnw', 'adfnw'))
        for name, act, fr, vs in (('attack', 'a', L, '0'), ('attack_quarter', 'a', L, '1'), ('attack_side', 'a', L, '2'), ('death', 'd', 'abcde', '0'), ('death_side', 'd', 'abcde', '2'),
                                  ('fidget', 'f', L, '0'), ('hit', 'n', 'abcdef', '02'), ('walk_front', 'w', L, '0'), ('walk_quarter', 'w', L, '1'), ('walk_side', 'w', L, '2'), ('walk_back', 'w', L, '4')):
            q = get(A[act], fr, vs)
            if act == 'd' and not six: q += [cell(rgba(n), n, 3) for v in vs for n in [f'{p}xa{v}'] if have(n)]
            sheet(q, 4, O / f'{name}.png')
        for v in '01234':
            for t, q in zip('abc', P): Image.fromarray(rgba(f'{p}{st}{v}', q)).save(O / f'raw/{p}{st}{v}_{t}.png')
