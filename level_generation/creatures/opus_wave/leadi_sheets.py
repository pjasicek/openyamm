"""leadi_sheets.py: enlarged raw native bitmaps of lead I's five characters (gamma 1.4, nearest), into <model>_opus/review/lead_native/, and the
single stand frames in tier colours as RGBA (review/lead_native/raw/) for overlays. The raw bitmap decides. Index 0 is the background."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[1]; R = C.parents[1]; A = R / 'assets_legacy'
DIRS = [A / f'{d}/assets_dev/engine/sprites' for d in ('sprites_mm8_monsters_20261019', 'sprites_monsters_remaining_20261021', 'sprites_mm7_monsters_20261021')]
FILES = {f.name.lower(): f for d in DIRS if d.exists() for f in d.iterdir() if f.name.lower()[:4] in ('m540', 'm436', 'm480', 'm476', 'm461')}
L = 'abcdefgh'
J = {'mm8_m540': ('m540', 'mm8', (541, 542, 543)), 'mm8_m436': ('m436', 'mm8', (437, 438, 439)), 'mm8_m480': ('m480', 'mm8', (481, 482, 483)),
     'mm8_m476': ('m476', 'mm8', (477, 478, 479)), 'mm7_m461': ('m461', 'mm7', (499, 505, 509))}
OUT = {'mm7_m461': 'mm8_m480_opus/review/lead_native_mm7'}


def palette(world, n):
    d = R / f'assets_dev/worlds/{world}/textures'
    f = next(p for p in d.iterdir() if p.name.lower() == f'pal{n}.act')
    return np.frombuffer(f.read_bytes()[:768], 'u1').reshape(256, 3)


def rgba(name, pal=None):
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


def ogre():
    N = C / 'mm6_ogr/native'; O = C / 'mm6_ogr_opus/review/lead_native'; (O / 'raw').mkdir(parents=True, exist_ok=True)
    g = lambda n: np.asarray(Image.open(N / f'{n}.png').convert('RGBA'))
    st = [f'ogrstda{v}' for v in range(5)]
    sheet([cell(g(n), n, 4) for n in st], 5, O / 'stand.png'); sheet([cell(g(n), n, 10, .34) for n in st], 3, O / 'head.png')
    for name, act in (('attack', 'atk'), ('death', 'die'), ('fidget', 'fgt'), ('hit', 'wnc')):
        sheet([cell(g(f'ogr{act}{f}0'), f'ogr{act}{f}0', 3) for f in L if (N / f'ogr{act}{f}0.png').exists()], 4, O / f'{name}.png')
    for v, name in (('0', 'walk_front'), ('1', 'walk_quarter'), ('2', 'walk_side')): sheet([cell(g(f'ogrwlk{f}{v}'), f'ogrwlk{f}{v}', 3) for f in 'abcdef'], 6, O / f'{name}.png')
    V = C / 'mm6_ogr/native_variants'; t = [np.asarray(Image.open(V / f'ogrstda{v}_{k}.png').convert('RGBA')) for k in (783, 784, 785) for v in (0, 1, 3)]
    sheet([cell(a, f'{k} v{v}', 4) for a, (k, v) in zip(t, [(k, v) for k in (783, 784, 785) for v in (0, 1, 3)])], 3, O / 'tiers.png')
    for v in range(5):
        Image.fromarray(g(st[v])).save(O / f'raw/{st[v]}.png')
        for k in (783, 784, 785): Image.open(V / f'ogrstda{v}_{k}.png').save(O / f'raw/ogrstda{v}_{k}.png')


if __name__ == '__main__':
    ogre()
    for m, (p, w, pals) in J.items():
        O = C / OUT.get(m, f'{m}_opus/review/lead_native'); (O / 'raw').mkdir(parents=True, exist_ok=True); P = [palette(w, n) for n in pals]
        get = lambda act, frames, views: [cell(rgba(n), n, 3) for f in frames for v in views for n in [f'{p}{act}{f}{v}'] if n + '.bmp' in FILES]
        sheet([cell(rgba(f'{p}sa{v}'), f'{p}sa{v}', 4) for v in '01234' if f'{p}sa{v}.bmp' in FILES], 5, O / 'stand.png')
        sheet([cell(rgba(f'{p}sa{v}'), f'{p}sa{v}', 10, .34) for v in '01234' if f'{p}sa{v}.bmp' in FILES], 3, O / 'head.png')
        sheet([cell(rgba(f'{p}sa{v}', q), f'{p}sa{v} pal{n}', 4) for n, q in zip(pals, P) for v in '013'], 3, O / 'tiers.png')
        for name, act, fr, vs in (('attack', 'a', L, '0'), ('attack_quarter', 'a', L, '1'), ('attack_side', 'a', L, '2'), ('death', 'd', 'abcde', '0'), ('death_side', 'd', 'abcde', '2'),
                                  ('fidget', 'f', 'abcdef', '0'), ('hit', 'n', 'abcdef', '02'), ('walk_front', 'w', L, '0'), ('walk_side', 'w', L, '2')):
            q = get(act, fr, vs)
            if act == 'd': q += [cell(rgba(n), n, 3) for v in vs for n in [f'{p}xa{v}'] if n + '.bmp' in FILES]
            sheet(q, 4, O / f'{name}.png')
        for v in '01234':
            for t, q in zip('abc', P): Image.fromarray(rgba(f'{p}sa{v}', q)).save(O / f'raw/{p}sa{v}_{t}.png')
